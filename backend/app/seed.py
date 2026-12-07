"""Seed the database with demo data.

Usage (from backend/):  python -m app.seed [--reset] [--showcase]
"""

import argparse
import random
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.constants import SLA_HOURS, Priority, TicketStatus
from app.database import Base, SessionLocal
from app.models import Category, Comment, Ticket, TicketActivity, User
from app.security import hash_password
from app.seed_data import (
    CATEGORIES,
    FOLLOW_UP_MESSAGES,
    INTERNAL_NOTES,
    PICKUP_MESSAGES,
    RESOLUTION_MESSAGES,
    SHOWCASE_AGENTS,
    SHOWCASE_CUSTOMER_NAMES,
    THANKS_MESSAGES,
    TICKETS,
    USERS,
)
from app.services.tickets import compute_due_at
from app.time_utils import utcnow

RESOLUTION_FACTORS = [0.3, 0.5, 0.8, 1.4]
WORKED_STATUSES = (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED, TicketStatus.CLOSED)
FINISHED_STATUSES = (TicketStatus.RESOLVED, TicketStatus.CLOSED)


def reset_database(db: Session) -> None:
    """Delete all rows (children first) but keep the Alembic-managed schema."""
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()


def _add_user(db: Session, email: str, name: str, role: str, password: str, active: bool = True):
    user = User(
        email=email,
        full_name=name,
        role=role,
        password_hash=hash_password(password),
        is_active=active,
    )
    db.add(user)
    return user


def _add_ticket(
    db: Session,
    *,
    index: int,
    title: str,
    description: str,
    category: Category,
    priority: str,
    status: str,
    created_at: datetime,
    requester: User,
    assignee: User | None,
    now: datetime,
) -> Ticket:
    """Build one ticket with a believable history. Fully deterministic for a given index."""

    def clamp(moment: datetime) -> datetime:
        return min(moment, now - timedelta(minutes=1))

    ticket = Ticket(
        title=title,
        description=description,
        category=category,
        priority=priority,
        status=status,
        requester=requester,
        assignee=assignee,
        created_at=created_at,
        due_at=compute_due_at(created_at, priority),
    )
    events: list[datetime] = [created_at]

    def activity(actor: User, action: str, old: str | None, new: str | None, when: datetime):
        ticket.activities.append(
            TicketActivity(
                actor=actor, action=action, from_value=old, to_value=new, created_at=when
            )
        )
        events.append(when)

    def comment(author: User, messages: list[str], when: datetime, internal: bool = False):
        body = messages[index % len(messages)]
        ticket.comments.append(
            Comment(author=author, body=body, is_internal=internal, created_at=when)
        )
        events.append(when)

    activity(requester, "created", None, TicketStatus.OPEN, created_at)
    if assignee:
        assigned_at = clamp(created_at + timedelta(minutes=30))
        activity(assignee, "assigned", "Unassigned", assignee.full_name, assigned_at)
    if assignee and status in WORKED_STATUSES:
        started_at = clamp(created_at + timedelta(hours=1))
        activity(
            assignee, "status_changed", TicketStatus.OPEN, TicketStatus.IN_PROGRESS, started_at
        )
        comment(assignee, PICKUP_MESSAGES, started_at)
    if assignee and index % 3 == 0:
        comment(assignee, INTERNAL_NOTES, clamp(created_at + timedelta(minutes=90)), internal=True)
    if assignee and status in FINISHED_STATUSES:
        factor = RESOLUTION_FACTORS[index % 4]
        hours = SLA_HOURS[Priority(priority)] * factor
        ticket.resolved_at = clamp(created_at + timedelta(hours=hours))
        activity(
            assignee, "status_changed", TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED,
            ticket.resolved_at,
        )  # fmt: skip
        comment(assignee, RESOLUTION_MESSAGES, ticket.resolved_at)
    if assignee and status == TicketStatus.CLOSED:
        ticket.closed_at = clamp(ticket.resolved_at + timedelta(hours=24))
        activity(
            requester, "status_changed", TicketStatus.RESOLVED, TicketStatus.CLOSED,
            ticket.closed_at,
        )  # fmt: skip
        comment(requester, THANKS_MESSAGES, ticket.closed_at)
    if status == TicketStatus.OPEN and index % 2 == 0:
        comment(requester, FOLLOW_UP_MESSAGES, clamp(created_at + timedelta(hours=2)))

    ticket.updated_at = max(events)
    db.add(ticket)
    return ticket


def _seed_showcase(
    db: Session, categories: dict[str, Category], agents: list[User], now: datetime
) -> int:
    """Add extra staff, customers and 160 random but reproducible tickets."""
    for email, name in SHOWCASE_AGENTS:
        agents.append(_add_user(db, email, name, "agent", "Agent@123"))
    customers = []
    for word in SHOWCASE_CUSTOMER_NAMES:
        number = len(customers) + 4
        email = f"customer{number}@helpdesk.test"
        customers.append(_add_user(db, email, f"Customer {word}", "customer", "Customer@123"))

    rng = random.Random(2024)
    for k in range(160):
        base = TICKETS[k % 40]
        priority = rng.choices(["low", "medium", "high", "urgent"], weights=[30, 40, 20, 10])[0]
        created_at = now - timedelta(hours=rng.uniform(1, 30 * 24))
        weights = [55, 30, 10, 5] if now - created_at > timedelta(days=7) else [15, 25, 30, 30]
        status = rng.choices(["closed", "resolved", "in_progress", "open"], weights)[0]
        if status == "open" and rng.random() < 0.6:
            assignee = None
        else:
            assignee = rng.choice(agents)
        _add_ticket(
            db,
            index=40 + k,
            title=base.title,
            description=base.description,
            category=categories[base.category],
            priority=priority,
            status=status,
            created_at=created_at,
            requester=rng.choice(customers),
            assignee=assignee,
            now=now,
        )
    return 160


def seed_database(db: Session, showcase: bool = False) -> dict[str, int]:
    now = utcnow()
    for email, name, role, password, active in USERS:
        _add_user(db, email, name, role, password, active)
    categories = {name: Category(name=name, description=text) for name, text in CATEGORIES}
    db.add_all(categories.values())
    db.flush()

    people = {user.email: user for user in db.scalars(select(User))}
    requesters = {
        "c1": people["customer@helpdesk.test"],
        "c2": people["customer2@helpdesk.test"],
        "c3": people["customer3@helpdesk.test"],
    }
    assignees = {"a1": people["agent1@helpdesk.test"], "a2": people["agent2@helpdesk.test"]}

    for number, seed in enumerate(TICKETS, start=1):
        _add_ticket(
            db,
            index=number,
            title=seed.title,
            description=seed.description,
            category=categories[seed.category],
            priority=seed.priority,
            status=seed.status,
            created_at=now - timedelta(days=seed.days, hours=seed.hours),
            requester=requesters[seed.requester],
            assignee=assignees.get(seed.assignee),
            now=now,
        )
    ticket_count = len(TICKETS)
    if showcase:
        ticket_count += _seed_showcase(db, categories, list(assignees.values()), now)
    db.commit()
    return {"users": db.query(User).count(), "tickets": ticket_count}


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the helpdesk database.")
    parser.add_argument("--reset", action="store_true", help="delete existing data first")
    parser.add_argument("--showcase", action="store_true", help="add ~160 extra tickets")
    args = parser.parse_args()

    with SessionLocal() as db:
        if args.reset:
            reset_database(db)
        elif db.scalar(select(User.id).limit(1)) is not None:
            print("Database already contains data. Use --reset to re-seed.")
            return
        counts = seed_database(db, showcase=args.showcase)
    print(f"Seeded {counts['users']} users and {counts['tickets']} tickets.")


if __name__ == "__main__":
    main()
