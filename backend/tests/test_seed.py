from sqlalchemy import func, select

from app.models import Category, Ticket, User
from app.seed import reset_database, seed_database
from app.services.tickets import overdue_condition


def _status_counts(db) -> dict[str, int]:
    rows = db.execute(select(Ticket.status, func.count()).group_by(Ticket.status)).all()
    return dict(rows)


def _count(db, model, *conditions) -> int:
    return db.scalar(select(func.count()).select_from(model).where(*conditions))


def test_seed_creates_expected_data(db):
    counts = seed_database(db)
    assert counts == {"users": 7, "tickets": 40}
    assert _count(db, User) == 7
    assert _count(db, Category) == 6
    assert _count(db, Ticket) == 40
    assert _status_counts(db) == {"open": 9, "in_progress": 8, "resolved": 12, "closed": 11}
    assert _count(db, Ticket, overdue_condition()) == 12


def test_reset_and_reseed_is_repeatable(db):
    seed_database(db)
    reset_database(db)
    assert _count(db, User) == 0
    assert _count(db, Ticket) == 0
    seed_database(db)
    assert _count(db, User) == 7
    assert _count(db, Ticket) == 40


def test_showcase_adds_extra_data(db):
    counts = seed_database(db, showcase=True)
    assert counts["tickets"] == 200
    assert _count(db, Ticket) == 200
    assert _count(db, User, User.role == "agent") == 4
    assert _count(db, User, User.role == "customer", User.is_active.is_(True)) == 9


def test_seed_passwords_work(client, db):
    seed_database(db)
    response = client.post(
        "/api/auth/login", json={"email": "admin@helpdesk.test", "password": "Admin@123"}
    )
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
