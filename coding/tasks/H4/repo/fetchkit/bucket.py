"""A token bucket that can be driven by an injected clock."""

from __future__ import annotations

import time

from .clock import Clock, SystemClock


class TokenBucket:
    """Allow short bursts up to ``capacity`` at a sustained ``rate``."""

    def __init__(
        self,
        rate: float,
        capacity: float,
        clock: Clock | None = None,
        tokens: float | None = None,
    ) -> None:
        if rate <= 0:
            raise ValueError("rate must be positive")
        if capacity <= 0:
            raise ValueError("capacity must be positive")

        self.rate = float(rate)
        self.capacity = float(capacity)
        self._clock = clock if clock is not None else SystemClock()
        initial = self.capacity if tokens is None else float(tokens)
        self._tokens = max(0.0, min(initial, self.capacity))
        self._updated = self._clock.now()

    @property
    def clock(self) -> Clock:
        """The clock this bucket advances against."""
        return self._clock

    @property
    def tokens(self) -> float:
        """The number of tokens currently available."""
        return self.available()

    def _refill(self, now: float | None = None) -> None:
        if now is None:
            now = time.monotonic()
        elapsed = now - self._updated
        if elapsed <= 0:
            return
        gained = int(elapsed * self.rate)
        if gained:
            self._tokens = min(self.capacity, self._tokens + gained)
            self._updated = now

    def available(self, now: float | None = None) -> float:
        """Return the tokens available at ``now``."""
        self._refill(now)
        return self._tokens

    def try_acquire(self, tokens: float = 1.0, now: float | None = None) -> bool:
        """Take ``tokens`` from the bucket when there are enough."""
        if tokens <= 0:
            raise ValueError("token count must be positive")
        if tokens > self.capacity:
            raise ValueError("cannot acquire more than the bucket capacity")

        moment = self._clock.now() if now is None else now
        self._refill(moment)
        if self._tokens + 1e-9 >= tokens:
            self._tokens -= tokens
            return True
        return False

    def time_until(self, tokens: float = 1.0, now: float | None = None) -> float:
        """Seconds until ``tokens`` will be available."""
        if tokens <= 0:
            raise ValueError("token count must be positive")
        if tokens > self.capacity:
            raise ValueError("cannot wait for more than the bucket capacity")

        moment = self._clock.now() if now is None else now
        self._refill(moment)
        if self._tokens >= tokens:
            return 0.0
        return (tokens - self._tokens) / self.rate
