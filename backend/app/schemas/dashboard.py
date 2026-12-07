from datetime import date

from pydantic import BaseModel

from app.schemas.tickets import TicketListItem


class DayCount(BaseModel):
    date: date
    count: int


class DashboardOut(BaseModel):
    total: int
    by_status: dict[str, int]
    by_priority: dict[str, int]
    overdue: int
    created_per_day: list[DayCount]
    avg_resolution_hours: float | None
    my_queue: list[TicketListItem]
