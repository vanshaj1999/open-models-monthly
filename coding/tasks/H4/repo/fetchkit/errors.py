"""Exceptions raised by the HTTP helper package."""

from __future__ import annotations


class FetchError(Exception):
    """Base class for client failures."""


class RateLimitExceeded(FetchError):
    """Raised when a request would have to wait longer than allowed."""

    def __init__(self, delay: float, limit: float) -> None:
        super().__init__(
            f"rate limit delay of {delay:.3f}s exceeds the {limit:.3f}s limit"
        )
        self.delay = delay
        self.limit = limit


class TransportError(FetchError):
    """Raised when the underlying transport cannot complete a request."""
