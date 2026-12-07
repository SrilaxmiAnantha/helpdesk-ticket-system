from enum import StrEnum


class Role(StrEnum):
    CUSTOMER = "customer"
    AGENT = "agent"
    ADMIN = "admin"


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


SLA_HOURS: dict[Priority, int] = {
    Priority.URGENT: 4,
    Priority.HIGH: 8,
    Priority.MEDIUM: 24,
    Priority.LOW: 72,
}

PRIORITY_RANK: dict[str, int] = {"low": 1, "medium": 2, "high": 3, "urgent": 4}

# Workflow graph: which target statuses are reachable from each status.
TRANSITIONS: dict[TicketStatus, set[TicketStatus]] = {
    TicketStatus.OPEN: {TicketStatus.IN_PROGRESS},
    TicketStatus.IN_PROGRESS: {TicketStatus.RESOLVED},
    TicketStatus.RESOLVED: {TicketStatus.CLOSED, TicketStatus.OPEN},  # close or reopen
    TicketStatus.CLOSED: {TicketStatus.OPEN},  # reopen
}

# Transitions a customer may perform on their own ticket.
CUSTOMER_TRANSITIONS: set[tuple[TicketStatus, TicketStatus]] = {
    (TicketStatus.RESOLVED, TicketStatus.CLOSED),
    (TicketStatus.RESOLVED, TicketStatus.OPEN),
    (TicketStatus.CLOSED, TicketStatus.OPEN),
}

ACTIVE_STATUSES = (TicketStatus.OPEN, TicketStatus.IN_PROGRESS)  # SLA clock only runs here
STAFF_ROLES = (Role.AGENT, Role.ADMIN)
