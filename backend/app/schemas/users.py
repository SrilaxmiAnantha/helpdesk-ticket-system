from pydantic import BaseModel, ConfigDict

from app.constants import Role
from app.schemas.common import UtcDatetime


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: UtcDatetime


class UserBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    role: str


class UserUpdate(BaseModel):
    role: Role | None = None
    is_active: bool | None = None
