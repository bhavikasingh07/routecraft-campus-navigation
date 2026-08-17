from datetime import UTC, datetime


def utc_now() -> datetime:
    """Naive UTC datetime, matching the naive DateTime columns used for SQLite storage."""
    return datetime.now(UTC).replace(tzinfo=None)
