from datetime import UTC, date, datetime, timedelta


def utcnow() -> datetime:
    return datetime.now(tz=UTC)


def lookback_range(days: int) -> tuple[date, date]:
    end_date = utcnow().date()
    start_date = end_date - timedelta(days=days)
    return start_date, end_date
