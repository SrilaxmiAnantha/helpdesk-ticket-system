from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.constants import ACTIVE_STATUSES, Priority, Role, TicketStatus
from app.models import Ticket, User
from app.schemas.dashboard import DashboardOut, DayCount
from app.schemas.tickets import TicketListItem
from app.services.tickets import overdue_condition, visibility_filter, visible_tickets_query
from app.time_utils import utcnow

CHART_DAYS = 14
QUEUE_SIZE = 10


def _count_by(db: Session, user: User, column, keys) -> dict[str, int]:
    """Count visible tickets per value of `column`, with a zero for every expected key."""
    counts = dict.fromkeys((str(key) for key in keys), 0)
    rows = db.execute(
        select(column, func.count()).where(visibility_filter(user)).group_by(column)
    ).all()
    for value, count in rows:
        counts[value] = count
    return counts


def _count_where(db: Session, user: User, *conditions) -> int:
    query = select(func.count()).select_from(Ticket).where(visibility_filter(user), *conditions)
    return db.scalar(query) or 0


def _created_per_day(db: Session, user: User) -> list[DayCount]:
    today = utcnow().date()
    first_day = today - timedelta(days=CHART_DAYS - 1)
    created = db.scalars(
        select(Ticket.created_at).where(
            visibility_filter(user),
            Ticket.created_at
            >= utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            - timedelta(days=CHART_DAYS - 1),
        )
    ).all()
    per_day = dict.fromkeys((first_day + timedelta(days=i) for i in range(CHART_DAYS)), 0)
    for created_at in created:
        per_day[created_at.date()] += 1
    return [DayCount(date=day, count=count) for day, count in per_day.items()]


def _avg_resolution_hours(db: Session, user: User) -> float | None:
    rows = db.execute(
        select(Ticket.created_at, Ticket.resolved_at).where(
            visibility_filter(user), Ticket.resolved_at.is_not(None)
        )
    ).all()
    if not rows:
        return None
    hours = [(resolved - created).total_seconds() / 3600 for created, resolved in rows]
    return round(sum(hours) / len(hours), 1)


def _my_queue(db: Session, user: User) -> list[TicketListItem]:
    if user.role == Role.CUSTOMER:
        return []
    query = (
        visible_tickets_query(user)
        .where(Ticket.assignee_id == user.id, Ticket.status.in_(ACTIVE_STATUSES))
        .order_by(Ticket.due_at.asc())
        .limit(QUEUE_SIZE)
    )
    return [TicketListItem.model_validate(ticket) for ticket in db.scalars(query)]


def build_dashboard(db: Session, user: User) -> DashboardOut:
    return DashboardOut(
        total=_count_where(db, user),
        by_status=_count_by(db, user, Ticket.status, TicketStatus),
        by_priority=_count_by(db, user, Ticket.priority, Priority),
        overdue=_count_where(db, user, overdue_condition()),
        created_per_day=_created_per_day(db, user),
        avg_resolution_hours=_avg_resolution_hours(db, user),
        my_queue=_my_queue(db, user),
    )
