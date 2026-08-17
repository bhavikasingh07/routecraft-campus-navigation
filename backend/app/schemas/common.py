from datetime import datetime, timezone
from typing import Annotated

from pydantic import BeforeValidator


def _to_naive_utc(value: object) -> object:
    """Normalizes incoming datetimes to naive UTC, matching the naive columns
    used for SQLite storage. The frontend sends `Date.toISOString()` values
    (timezone-aware, suffixed with "Z"); comparing those directly against a
    naive `utc_now()` raises TypeError, so every datetime field crossing the
    API boundary goes through this first.
    """
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, datetime) and value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


NaiveUTCDatetime = Annotated[datetime, BeforeValidator(_to_naive_utc)]
