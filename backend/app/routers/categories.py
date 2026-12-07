from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.constants import Role
from app.deps import CurrentUser, DbSession, require_roles
from app.models import Category, Ticket, User
from app.schemas.categories import CategoryCreate, CategoryOut, CategoryUpdate

router = APIRouter(prefix="/api/categories", tags=["categories"])

AdminUser = Annotated[User, Depends(require_roles(Role.ADMIN))]


def _get_category(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
    return category


def _ensure_name_free(db: Session, name: str, ignore_id: int | None = None) -> None:
    query = select(Category).where(func.lower(Category.name) == name.lower())
    existing = db.scalar(query)
    if existing is not None and existing.id != ignore_id:
        raise HTTPException(status.HTTP_409_CONFLICT, "Category name already exists")


@router.get("", response_model=list[CategoryOut])
def list_categories(db: DbSession, _user: CurrentUser) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)))


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(data: CategoryCreate, db: DbSession, _admin: AdminUser) -> Category:
    _ensure_name_free(db, data.name)
    category = Category(name=data.name, description=data.description)
    db.add(category)
    db.commit()
    return category


@router.patch("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int, data: CategoryUpdate, db: DbSession, _admin: AdminUser
) -> Category:
    category = _get_category(db, category_id)
    if data.name is not None:
        _ensure_name_free(db, data.name, ignore_id=category.id)
        category.name = data.name
    if data.description is not None:
        category.description = data.description
    db.commit()
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: DbSession, _admin: AdminUser) -> Response:
    category = _get_category(db, category_id)
    used_by = db.scalar(
        select(func.count()).select_from(Ticket).where(Ticket.category_id == category.id)
    )
    if used_by:
        raise HTTPException(status.HTTP_409_CONFLICT, f"Category is used by {used_by} tickets")
    db.delete(category)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
