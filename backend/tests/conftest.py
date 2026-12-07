import os

# Must be set before anything from `app` is imported (settings are cached on first use).
os.environ["JWT_SECRET"] = "test-secret-for-pytest-runs-only-0123456789"
os.environ["BCRYPT_ROUNDS"] = "4"
os.environ["E2E"] = "false"

from collections.abc import Callable, Iterator  # noqa: E402
from datetime import timedelta  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import Engine, create_engine, update  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Category, Ticket, User  # noqa: E402
from app.security import hash_password  # noqa: E402
from app.time_utils import utcnow  # noqa: E402

PASSWORD = "Password@123"


@pytest.fixture
def engine(tmp_path) -> Iterator[Engine]:
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    with Session(engine, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def client(engine: Engine) -> Iterator[TestClient]:
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db() -> Iterator[Session]:
        with testing_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def users(db: Session) -> dict[str, User]:
    rows = {
        "admin": ("admin@test.io", "Admin User", "admin", True),
        "agent1": ("agent1@test.io", "Agent One", "agent", True),
        "agent2": ("agent2@test.io", "Agent Two", "agent", True),
        "customer1": ("customer1@test.io", "Customer One", "customer", True),
        "customer2": ("customer2@test.io", "Customer Two", "customer", True),
        "inactive": ("inactive@test.io", "Inactive Person", "customer", False),
    }
    created = {}
    for key, (email, name, role, active) in rows.items():
        created[key] = User(
            email=email,
            full_name=name,
            role=role,
            is_active=active,
            password_hash=hash_password(PASSWORD),
        )
        db.add(created[key])
    db.commit()
    return created


@pytest.fixture
def categories(db: Session) -> dict[str, Category]:
    created = {name: Category(name=name) for name in ("Hardware", "Software")}
    db.add_all(created.values())
    db.commit()
    return created


@pytest.fixture
def auth_headers(client: TestClient, users: dict[str, User]) -> Callable[[str], dict[str, str]]:
    def build(key: str) -> dict[str, str]:
        response = client.post(
            "/api/auth/login", json={"email": users[key].email, "password": PASSWORD}
        )
        assert response.status_code == 200, response.text
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return build


@pytest.fixture
def make_ticket(client: TestClient, auth_headers, categories: dict[str, Category]) -> Callable:
    def build(as_user: str = "customer1", **overrides) -> dict:
        payload = {
            "title": "Printer not working",
            "description": "It prints blank pages.",
            "category_id": categories["Hardware"].id,
            "priority": "medium",
        } | overrides
        response = client.post("/api/tickets", json=payload, headers=auth_headers(as_user))
        assert response.status_code == 201, response.text
        return response.json()

    return build


@pytest.fixture
def set_ticket_times(db: Session) -> Callable[..., None]:
    """Move a ticket's timestamps into the past, e.g. set_ticket_times(5, hours_ago=30)."""

    def change(ticket_id: int, hours_ago: float, resolved_after_hours: float | None = None) -> None:
        created = utcnow() - timedelta(hours=hours_ago)
        values: dict = {"created_at": created, "due_at": created}
        if resolved_after_hours is not None:
            values["resolved_at"] = created + timedelta(hours=resolved_after_hours)
        db.execute(update(Ticket).where(Ticket.id == ticket_id).values(**values))
        db.commit()

    return change


@pytest.fixture
def assign(client: TestClient, auth_headers, users: dict[str, User]) -> Callable:
    """assign(ticket_id, "agent1") assigns the ticket as admin and returns the response."""

    def do_assign(ticket_id: int, assignee_key: str | None, as_user: str = "admin"):
        assignee_id = users[assignee_key].id if assignee_key else None
        return client.post(
            f"/api/tickets/{ticket_id}/assign",
            json={"assignee_id": assignee_id},
            headers=auth_headers(as_user),
        )

    return do_assign


@pytest.fixture
def set_status(client: TestClient, auth_headers) -> Callable:
    """set_status(ticket_id, "resolved", "agent1") posts a status change."""

    def do_set(ticket_id: int, new_status: str, as_user: str = "admin"):
        return client.post(
            f"/api/tickets/{ticket_id}/status",
            json={"status": new_status},
            headers=auth_headers(as_user),
        )

    return do_set
