from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.constants import Priority, TicketStatus
from app.schemas.categories import CategoryOut
from app.schemas.common import UtcDatetime
from app.schemas.users import UserBrief


def _strip_text(value: str | None, minimum: int) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if len(value) < minimum:
        raise ValueError(f"Text must have at least {minimum} characters")
    return value


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    category_id: int
    priority: Priority = Priority.MEDIUM

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        return _strip_text(value, 3)


class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    category_id: int | None = None
    priority: Priority | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str | None) -> str | None:
        return _strip_text(value, 3)


class StatusChange(BaseModel):
    status: TicketStatus


class AssignRequest(BaseModel):
    assignee_id: int | None


class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    is_internal: bool = False

    @field_validator("body")
    @classmethod
    def strip_body(cls, value: str) -> str:
        return _strip_text(value, 1)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    body: str
    is_internal: bool
    author: UserBrief
    created_at: UtcDatetime


class ActivityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    action: str
    from_value: str | None
    to_value: str | None
    actor: UserBrief
    created_at: UtcDatetime


class TicketListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
    priority: str
    category: CategoryOut
    requester: UserBrief
    assignee: UserBrief | None
    due_at: UtcDatetime
    is_overdue: bool
    created_at: UtcDatetime
    updated_at: UtcDatetime


class TicketDetail(TicketListItem):
    description: str
    resolved_at: UtcDatetime | None
    closed_at: UtcDatetime | None
    comments: list[CommentOut]
    activity: list[ActivityOut] = Field(validation_alias="activities")
    allowed_transitions: list[TicketStatus] = []
