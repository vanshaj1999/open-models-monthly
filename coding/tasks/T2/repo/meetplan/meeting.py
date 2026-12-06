"""The meeting value object used by the scheduler."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, datetime

from .timeframes import DEFAULT_ZONE, shift_minutes, wall_time


@dataclass(frozen=True)
class Meeting:
    """A single meeting on the calendar."""

    title: str
    starts_at: datetime
    minutes: int = 30
    location: str = ""

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("a meeting needs a title")
        if self.starts_at.tzinfo is None:
            raise ValueError("meeting times must carry a time zone")
        if self.minutes <= 0:
            raise ValueError("a meeting must last at least one minute")

    @property
    def ends_at(self) -> datetime:
        """When the meeting finishes."""
        return shift_minutes(self.starts_at, self.minutes)

    @property
    def zone_name(self) -> str:
        """The IANA name of the zone the meeting is booked in."""
        return getattr(self.starts_at.tzinfo, "key", DEFAULT_ZONE)

    def moved_to(self, day: date) -> "Meeting":
        """A copy of this meeting on another calendar day, same wall clock."""
        return replace(
            self,
            starts_at=wall_time(
                day,
                self.starts_at.hour,
                self.starts_at.minute,
                self.zone_name,
            ),
        )

    def with_duration(self, minutes: int) -> "Meeting":
        """A copy of this meeting with a different length."""
        if minutes <= 0:
            raise ValueError("a meeting must last at least one minute")
        return replace(self, minutes=minutes)

    def overlaps(self, other: "Meeting") -> bool:
        """Whether the two meetings share any time."""
        return self.starts_at < other.ends_at and other.starts_at < self.ends_at
