"""One stored value together with its bookkeeping timestamps."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Entry:
    """A cached value and the times used to expire and order it."""

    value: object
    expires_at: float
    last_used: float

    def expired(self, now: float) -> bool:
        """Whether the entry is no longer valid at ``now``."""
        return now >= self.expires_at

    def read(self, now: float, ttl: float) -> None:
        """Record that the entry was read at ``now``."""
        self.last_used = now
        self.expires_at = now + ttl
