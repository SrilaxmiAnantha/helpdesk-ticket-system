from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response, status

from app.constants import STAFF_ROLES, Priority, Role, TicketStatus
from app.deps import CurrentUser, DbSession, require_roles
from app.models import Comment, User
from app.schemas.common import Page
from app.schemas.tickets import (
    AssignRequest,
    CommentCreate,
    CommentOut,
    StatusChange,
    TicketCreate,
    TicketDetail,
    TicketListItem,
    TicketUpdate,
)
from app.services import tickets as service

router = APIRouter(prefix="/api/tickets", tags=["tickets"])

AdminUser = Annotated[User, Depends(require_roles(Role.ADMIN))]
StaffUser = Annotated[User, Depends(require_roles(*STAFF_ROLES))]

SortOption = Literal[
    "created_at", "-created_at", "updated_at", "-updated_at",
    "due_at", "-due_at", "priority", "-priority", "title", "-title",
]  # fmt: skip


@router.get("", response_model=Page[TicketListItem])
def list_tickets(
    db: DbSession,
    user: CurrentUser,
    q: str | None = None,
    status: TicketStatus | None = None,
    priority: Priority | None = None,
    category_id: int | None = None,
    assignee: str | None = None,
    overdue: bool = False,
    sort: SortOption = "-created_at",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> Page[TicketListItem]:
    filters = service.TicketFilters(
        q=q,
        status=status,
        priority=priority,
        category_id=category_id,
        assignee=assignee,
        overdue=overdue,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    return service.list_tickets(db, user, filters)


@router.post("", response_model=TicketDetail, status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, db: DbSession, user: CurrentUser) -> TicketDetail:
    ticket = service.create_ticket(db, data, user)
    return service.ticket_detail(ticket, user)


@router.get("/{ticket_id}", response_model=TicketDetail)
def get_ticket(ticket_id: int, db: DbSession, user: CurrentUser) -> TicketDetail:
    ticket = service.get_visible_ticket(db, ticket_id, user)
    return service.ticket_detail(ticket, user)


@router.patch("/{ticket_id}", response_model=TicketDetail)
def update_ticket(
    ticket_id: int, data: TicketUpdate, db: DbSession, user: CurrentUser
) -> TicketDetail:
    ticket = service.get_visible_ticket(db, ticket_id, user)
    service.update_ticket(db, ticket, data, user)
    return service.ticket_detail(ticket, user)


@router.post("/{ticket_id}/status", response_model=TicketDetail)
def change_status(
    ticket_id: int, data: StatusChange, db: DbSession, user: CurrentUser
) -> TicketDetail:
    ticket = service.get_visible_ticket(db, ticket_id, user)
    service.change_status(db, ticket, data.status, user)
    return service.ticket_detail(ticket, user)


@router.post("/{ticket_id}/assign", response_model=TicketDetail)
def assign_ticket(
    ticket_id: int, data: AssignRequest, db: DbSession, user: StaffUser
) -> TicketDetail:
    ticket = service.get_visible_ticket(db, ticket_id, user)
    service.assign_ticket(db, ticket, data.assignee_id, user)
    return service.ticket_detail(ticket, user)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: DbSession, user: AdminUser) -> Response:
    ticket = service.get_visible_ticket(db, ticket_id, user)
    db.delete(ticket)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{ticket_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED
)
def add_comment(ticket_id: int, data: CommentCreate, db: DbSession, user: CurrentUser) -> Comment:
    ticket = service.get_visible_ticket(db, ticket_id, user)
    return service.add_comment(db, ticket, data, user)
