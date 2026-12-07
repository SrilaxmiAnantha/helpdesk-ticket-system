from fastapi import APIRouter

from app.deps import CurrentUser, DbSession
from app.schemas.dashboard import DashboardOut
from app.services.dashboard import build_dashboard

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardOut)
def get_dashboard(db: DbSession, user: CurrentUser) -> DashboardOut:
    return build_dashboard(db, user)
