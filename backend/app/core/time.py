from datetime import datetime, timezone


def ensure_utc(value: datetime) -> datetime:
    """Attach UTC tzinfo to a naive datetime (SQLite drops tzinfo on read; Postgres keeps it)."""
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)
