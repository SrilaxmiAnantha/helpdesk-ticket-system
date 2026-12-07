from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import auth, categories, dashboard, testing, tickets, users


def create_app() -> FastAPI:
    settings = get_settings()
    if settings.uses_default_secret and not settings.database_url.startswith("sqlite"):
        raise RuntimeError("Set a real JWT_SECRET before using a non-SQLite database")
    app = FastAPI(title="Helpdesk Ticket System API", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(categories.router)
    app.include_router(tickets.router)
    app.include_router(dashboard.router)
    if settings.e2e:
        app.include_router(testing.router)

    @app.get("/api/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
