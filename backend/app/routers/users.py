from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select

from app.constants import STAFF_ROLES, Role
from app.deps import DbSession, require_roles
from app.models import User
from app.schemas.users import UserBrief, UserOut, UserUpdate

router = APIRouter(prefix="/api/users", tags=["users"])

AdminUser = Annotated[User, Depends(require_roles(Role.ADMIN))]
StaffUser = Annotated[User, Depends(require_roles(*STAFF_ROLES))]


@router.get("", response_model=list[UserOut])
def list_users(
    db: DbSession, _admin: AdminUser, role: Role | None = None, q: str | None = None
) -> list[User]:
    query = select(User).order_by(User.id)
    if role:
        query = query.where(User.role == role)
    if q:
        pattern = f"%{q}%"
        query = query.where(or_(User.full_name.ilike(pattern), User.email.ilike(pattern)))
    return list(db.scalars(query))


@router.get("/assignees", response_model=list[UserBrief])
def list_assignees(db: DbSession, _staff: StaffUser) -> list[User]:
    query = (
        select(User)
        .where(User.is_active.is_(True), User.role.in_(STAFF_ROLES))
        .order_by(User.full_name)
    )
    return list(db.scalars(query))


@router.patch("/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserUpdate, db: DbSession, admin: AdminUser) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if user.id == admin.id:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "You cannot change your own role or active status"
        )
    if data.role is not None:
        user.role = data.role
    if data.is_active is not None:
        user.is_active = data.is_active
    db.commit()
    return user
