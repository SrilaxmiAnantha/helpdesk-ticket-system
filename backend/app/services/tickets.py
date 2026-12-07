import math
from dataclasses import dataclass
from datetime import datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import Select, case, func, or_, select, true
from sqlalchemy.orm import Session, selectinload

from app.constants import (
    ACTIVE_STATUSES,
    CUSTOMER_TRANSITIONS,
    PRIORITY_RANK,
    SLA_HOURS,
    TRANSITIONS,
    Priority,
    Role,
    TicketStatus,
)
from app.models import Category, Comment, Ticket, TicketActivity, User
from app.schemas.common import Page
from app.schemas.tickets import (
    CommentCreate,
    TicketCreate,
    TicketDetail,
    TicketListItem,
    TicketUpdate,
)
from app.time_utils import utcnow

NO_PERMISSION = "You do not have permission to perform this action"
TRANSITION_ORDER = [
    TicketStatus.IN_PROGRESS,
    TicketStatus.RESOLVED,
    TicketStatus.CLOSED,
    TicketStatus.OPEN,
]


@dataclass
class TicketFilters:
    """Validated query parameters for the ticket list."""

    q: str | None = None
    status: TicketStatus | None = None
    priority: Priority | None = None
    category_id: int | None = None
    assignee: str | None = None
    overdue: bool = False
    sort: str = "-created_at"
    page: int = 1
    page_size: int = 10


# ---------- SLA and visibility ----------


def compute_due_at(created_at: datetime, priority: str) -> datetime:
    return created_at + timedelta(hours=SLA_HOURS[Priority(priority)])


def overdue_condition():
    """SQL condition matching tickets whose SLA deadline has passed while still active."""
    return Ticket.status.in_(ACTIVE_STATUSES) & (Ticket.due_at < utcnow())


def visibility_filter(user: User):
    """Customers only see their own tickets; staff see everything."""
    if user.role == Role.CUSTOMER:
        return Ticket.requester_id == user.id
    return true()


def visible_tickets_query(user: User) -> Select[tuple[Ticket]]:
    return (
        select(Ticket)
        .where(visibility_filter(user))
        .options(
            selectinload(Ticket.requester),
            selectinload(Ticket.assignee),
            selectinload(Ticket.category),
        )
    )


def get_visible_ticket(db: Session, ticket_id: int, user: User) -> Ticket:
    query = visible_tickets_query(user).where(Ticket.id == ticket_id)
    ticket = db.scalars(query).first()
    if ticket is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ticket not found")
    return ticket


def add_activity(
    db: Session,
    ticket: Ticket,
    actor: User,
    action: str,
    from_value: str | None,
    to_value: str | None,
) -> None:
    activity = TicketActivity(actor=actor, action=action, from_value=from_value, to_value=to_value)
    ticket.activities.append(activity)
    db.add(activity)


def _get_category(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Category not found")
    return category


# ---------- Create and edit ----------


def create_ticket(db: Session, data: TicketCreate, user: User) -> Ticket:
    category = _get_category(db, data.category_id)
    now = utcnow()
    ticket = Ticket(
        title=data.title,
        description=data.description,
        priority=data.priority,
        status=TicketStatus.OPEN,
        category=category,
        requester=user,
        due_at=compute_due_at(now, data.priority),
        created_at=now,
        updated_at=now,
    )
    db.add(ticket)
    add_activity(db, ticket, user, "created", None, TicketStatus.OPEN)
    db.commit()
    return ticket


def update_ticket(db: Session, ticket: Ticket, data: TicketUpdate, user: User) -> Ticket:
    if user.role == Role.CUSTOMER:
        if data.category_id is not None or data.priority is not None:
            raise HTTPException(status.HTTP_403_FORBIDDEN, NO_PERMISSION)
        if ticket.status != TicketStatus.OPEN:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Ticket can only be edited while it is open"
            )
    if data.title is not None:
        ticket.title = data.title
    if data.description is not None:
        ticket.description = data.description
    if data.category_id is not None:
        ticket.category = _get_category(db, data.category_id)
    if data.priority is not None and data.priority != ticket.priority:
        add_activity(db, ticket, user, "priority_changed", ticket.priority, data.priority)
        ticket.priority = data.priority
        ticket.due_at = compute_due_at(ticket.created_at, data.priority)
    db.commit()
    return ticket


# ---------- Status workflow ----------


def check_transition(ticket: Ticket, new_status: TicketStatus, user: User) -> None:
    old_status = TicketStatus(ticket.status)
    if new_status not in TRANSITIONS[old_status]:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Invalid status transition from {old_status} to {new_status}",
        )
    if user.role == Role.CUSTOMER:
        if (old_status, new_status) not in CUSTOMER_TRANSITIONS:
            raise HTTPException(status.HTTP_403_FORBIDDEN, NO_PERMISSION)
    elif user.role == Role.AGENT and ticket.assignee_id != user.id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Only the assigned agent or an admin can change the status",
        )
    if new_status == TicketStatus.IN_PROGRESS and ticket.assignee_id is None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Ticket must be assigned before work starts"
        )


def allowed_transitions(ticket: Ticket, user: User) -> list[TicketStatus]:
    allowed = []
    for target in TRANSITION_ORDER:
        try:
            check_transition(ticket, target, user)
        except HTTPException:
            continue
        allowed.append(target)
    return allowed


def change_status(db: Session, ticket: Ticket, new_status: TicketStatus, user: User) -> Ticket:
    check_transition(ticket, new_status, user)
    old_status = ticket.status
    now = utcnow()
    if new_status == TicketStatus.RESOLVED:
        ticket.resolved_at = now
    elif new_status == TicketStatus.CLOSED:
        ticket.closed_at = now
    elif new_status == TicketStatus.OPEN:  # reopen; due_at deliberately stays unchanged
        ticket.resolved_at = None
        ticket.closed_at = None
    ticket.status = new_status
    add_activity(db, ticket, user, "status_changed", old_status, new_status)
    db.commit()
    return ticket


# ---------- Assignment ----------


def assign_ticket(db: Session, ticket: Ticket, assignee_id: int | None, user: User) -> Ticket:
    if ticket.status == TicketStatus.CLOSED:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cannot assign a closed ticket")
    assignee = None
    if assignee_id is not None:
        assignee = db.get(User, assignee_id)
        if assignee is None or not assignee.is_active or assignee.role == Role.CUSTOMER:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Assignee must be an active agent or admin"
            )
    elif ticket.status == TicketStatus.IN_PROGRESS:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Cannot unassign a ticket that is in progress"
        )
    if assignee_id == ticket.assignee_id:
        return ticket
    old_name = ticket.assignee.full_name if ticket.assignee else "Unassigned"
    new_name = assignee.full_name if assignee else "Unassigned"
    ticket.assignee = assignee
    add_activity(db, ticket, user, "assigned", old_name, new_name)
    db.commit()
    return ticket


# ---------- Comments ----------


def add_comment(db: Session, ticket: Ticket, data: CommentCreate, user: User) -> Comment:
    if data.is_internal and user.role == Role.CUSTOMER:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Customers cannot create internal notes")
    if ticket.status == TicketStatus.CLOSED:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cannot comment on a closed ticket")
    comment = Comment(author=user, body=data.body, is_internal=data.is_internal)
    ticket.comments.append(comment)
    db.add(comment)
    db.commit()
    return comment


# ---------- Listing ----------


def _order_by(sort: str):
    column_name = sort.lstrip("-")
    if column_name == "priority":
        column = case(PRIORITY_RANK, value=Ticket.priority)
    else:
        column = getattr(Ticket, column_name)
    return column.desc() if sort.startswith("-") else column.asc()


def _apply_assignee_filter(query: Select, assignee: str, user: User) -> Select:
    if assignee == "me":
        return query.where(Ticket.assignee_id == user.id)
    if assignee == "unassigned":
        return query.where(Ticket.assignee_id.is_(None))
    if assignee.isdigit():
        return query.where(Ticket.assignee_id == int(assignee))
    raise HTTPException(422, "Invalid assignee filter")


def list_tickets(db: Session, user: User, filters: TicketFilters) -> Page[TicketListItem]:
    query = visible_tickets_query(user)
    if filters.q:
        pattern = f"%{filters.q}%"
        query = query.where(or_(Ticket.title.ilike(pattern), Ticket.description.ilike(pattern)))
    if filters.status:
        query = query.where(Ticket.status == filters.status)
    if filters.priority:
        query = query.where(Ticket.priority == filters.priority)
    if filters.category_id:
        query = query.where(Ticket.category_id == filters.category_id)
    if filters.assignee:
        query = _apply_assignee_filter(query, filters.assignee, user)
    if filters.overdue:
        query = query.where(overdue_condition())

    total = db.scalar(select(func.count()).select_from(query.order_by(None).subquery())) or 0
    query = query.order_by(_order_by(filters.sort), Ticket.id.desc())
    query = query.offset((filters.page - 1) * filters.page_size).limit(filters.page_size)
    tickets = db.scalars(query).all()
    return Page[TicketListItem](
        items=[TicketListItem.model_validate(ticket) for ticket in tickets],
        total=total,
        page=filters.page,
        page_size=filters.page_size,
        pages=math.ceil(total / filters.page_size),
    )


def ticket_detail(ticket: Ticket, user: User) -> TicketDetail:
    detail = TicketDetail.model_validate(ticket)
    if user.role == Role.CUSTOMER:
        detail.comments = [comment for comment in detail.comments if not comment.is_internal]
    detail.allowed_transitions = allowed_transitions(ticket, user)
    return detail
