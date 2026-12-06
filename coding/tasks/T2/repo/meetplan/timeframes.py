"""Calendar helpers for meetings that live in a named time zone."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

DEFAULT_ZONE = "Australia/Adelaide"


def zone(name: str = DEFAULT_ZONE) -> ZoneInfo:
    """Look up a time zone by its IANA name."""
    return ZoneInfo(name)


def wall_time(
    day: date,
    hour: int,
    minute: int = 0,
    name: str = DEFAULT_ZONE,
) -> datetime:
    """Build an aware datetime for a wall-clock time on ``day``."""
    return datetime.combine(day, time(hour, minute), tzinfo=zone(name))


def shift_days(moment: datetime, days: int) -> datetime:
    """Move ``moment`` by a number of calendar days.

    The conversion goes through UTC so that the result is independent of the
    server's own zone; the original zone is restored before returning.
    """
    in_utc = moment.astimezone(timezone.utc)
    return (in_utc + timedelta(days=days)).astimezone(moment.tzinfo)


def shift_minutes(moment: datetime, minutes: int) -> datetime:
    """Move ``moment`` by a number of minutes."""
    return moment + timedelta(minutes=minutes)


def local_day(moment: datetime) -> date:
    """The calendar day shown on the wall clock for ``moment``."""
    return moment.date()


def local_clock(moment: datetime) -> str:
    """The wall-clock time of ``moment`` as ``HH:MM``."""
    return moment.strftime("%H:%M")


def format_slot(moment: datetime) -> str:
    """Render a meeting slot the way the agenda shows it."""
    return moment.strftime("%a %d %b %Y, %H:%M %Z")
