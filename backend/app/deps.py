from collections.abc import Callable
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.constants import Role
from app.database import get_db
from app.models import User
from app.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: DbSession,
) -> User:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    invalid = HTTPException(status.HTTP_401_UNAUTHORIZED, "Could not validate credentials")
    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.PyJWTError:
        raise invalid from None
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise invalid
    return user


def require_roles(*roles: Role) -> Callable[[User], User]:
    """Build a dependency that only lets users with one of the given roles through."""

    def dependency(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in roles:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, "You do not have permission to perform this action"
            )
        return user

    return dependency


CurrentUser = Annotated[User, Depends(get_current_user)]
