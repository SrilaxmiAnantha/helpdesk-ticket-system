import re
from datetime import UTC, datetime
from typing import Annotated

from pydantic import BaseModel, PlainSerializer

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


def _to_utc_iso(value: datetime) -> str:
    return value.replace(tzinfo=UTC).isoformat().replace("+00:00", "Z")


# Naive UTC datetime that is written out as ISO 8601 with a "Z" suffix.
UtcDatetime = Annotated[datetime, PlainSerializer(_to_utc_iso, return_type=str)]


class Page[T](BaseModel):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int  # ceil(total / page_size), 0 when total == 0


def normalise_email(value: str) -> str:
    """Strip and lower-case an email, then check its shape with a simple regex."""
    value = value.strip().lower()
    if not re.match(EMAIL_PATTERN, value):
        raise ValueError("Invalid email address")
    return value
