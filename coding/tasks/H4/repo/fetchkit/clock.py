"""Clocks used by the rate limiter.

The code never reads the wall clock directly; tests pass a manual clock so
that waiting is instant and repeatable.
"""

from __future__ import annotations

import time
from typing import Protocol


class Clock(Protocol):
    """The two clock operations the limiter needs."""

    def now(self) -> float:
        """The current time in seconds."""

    def sleep(self, seconds: float) -> None:
        """Block for ``seconds`` of clock time."""


class SystemClock:
    """A monotonic clock backed by the operating system."""

    def now(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        if seconds > 0:
            time.sleep(seconds)


class ManualClock:
    """A clock that only moves when it is told to."""

    def __init__(self, start: float = 0.0) -> None:
        self._now = float(start)
        self._sleeps: list[float] = []

    def now(self) -> float:
        return self._now

    def sleep(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("sleep duration cannot be negative")
        self._sleeps.append(seconds)
        self._now += seconds

    def advance(self, seconds: float) -> None:
        """Move the clock forward without recording a sleep."""
        if seconds < 0:
            raise ValueError("advance duration cannot be negative")
        self._now += seconds

    @property
    def sleeps(self) -> tuple[float, ...]:
        """Every sleep the clock has been asked to perform."""
        return tuple(self._sleeps)
