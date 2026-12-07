from datetime import UTC, datetime


def utcnow() -> datetime:
    """Current time as a naive UTC datetime (all columns store naive UTC)."""
    return datetime.now(UTC).replace(tzinfo=None)
