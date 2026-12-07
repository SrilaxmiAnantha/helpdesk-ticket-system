from fastapi import APIRouter

from app.deps import DbSession
from app.seed import reset_database, seed_database

router = APIRouter(prefix="/api/test", tags=["testing"])


@router.post("/reset")
def reset(db: DbSession) -> dict[str, int | str]:
    """Wipe the database and re-seed it. Only mounted when E2E=true."""
    reset_database(db)
    counts = seed_database(db)
    return {"status": "reset", **counts}
