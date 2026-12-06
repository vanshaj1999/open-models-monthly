"""Counters for the rate limited client."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RequestStats:
    """A running summary of client activity."""

    sent: int = 0
    throttled: int = 0
    waited: float = 0.0

    def record_sent(self) -> None:
        self.sent += 1

    def record_throttled(self) -> None:
        self.throttled += 1

    def record_wait(self, seconds: float) -> None:
        self.waited += seconds

    def reset(self) -> None:
        """Clear every counter."""
        self.sent = 0
        self.throttled = 0
        self.waited = 0.0
