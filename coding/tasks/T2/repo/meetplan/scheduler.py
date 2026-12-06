"""Build daily and weekly meeting series."""

from __future__ import annotations

from dataclasses import replace

from .meeting import Meeting
from .timeframes import shift_days


def daily_series(first: Meeting, count: int) -> list[Meeting]:
    """Return ``count`` meetings, one calendar day apart.

    Every meeting keeps the wall-clock time of ``first``; only the calendar
    day changes. Passing ``count=0`` returns an empty list.
    """
    if count < 0:
        raise ValueError("count cannot be negative")
    return [
        replace(first, starts_at=shift_days(first.starts_at, offset))
        for offset in range(count)
    ]


def weekly_series(first: Meeting, count: int) -> list[Meeting]:
    """Return ``count`` meetings, one calendar week apart."""
    if count < 0:
        raise ValueError("count cannot be negative")
    return [
        replace(first, starts_at=shift_days(first.starts_at, 7 * offset))
        for offset in range(count)
    ]


def next_occurrence(meeting: Meeting) -> Meeting:
    """The same meeting one day later."""
    return replace(meeting, starts_at=shift_days(meeting.starts_at, 1))


def next_week(meeting: Meeting) -> Meeting:
    """The same meeting one week later."""
    return replace(meeting, starts_at=shift_days(meeting.starts_at, 7))
