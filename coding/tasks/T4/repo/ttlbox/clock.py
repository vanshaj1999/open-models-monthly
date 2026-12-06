"""Clock helpers so the cache can be driven without sleeping."""

from __future__ import annotations

import time
from collections.abc import Callable

Clock = Callable[[], float]


def monotonic() -> float:
    """Seconds from an arbitrary starting point."""
    return time.monotonic()


class ManualClock:
    """A clock whose value only moves when the caller advances it."""

    def __init__(self, start: float = 0.0) -> None:
        self._now = float(start)

    def __call__(self) -> float:
        return self._now

    @property
    def now(self) -> float:
        """The current reading without calling the clock."""
        return self._now

    def advance(self, seconds: float) -> float:
        """Move the clock forward and return the new reading."""
        if seconds < 0:
            raise ValueError("a manual clock cannot move backwards")
        self._now += float(seconds)
        return self._now
