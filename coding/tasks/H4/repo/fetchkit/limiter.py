"""An HTTP client wrapper that waits for a token before each request."""

from __future__ import annotations

from collections.abc import Mapping

from .bucket import TokenBucket
from .clock import Clock
from .errors import RateLimitExceeded
from .stats import RequestStats
from .transport import Request, Response, Transport


class RateLimitedClient:
    """Send requests through a transport at a limited rate."""

    def __init__(
        self,
        transport: Transport,
        bucket: TokenBucket,
        clock: Clock | None = None,
        max_wait: float = 5.0,
        stats: RequestStats | None = None,
    ) -> None:
        if max_wait < 0:
            raise ValueError("max_wait cannot be negative")
        self._transport = transport
        self._bucket = bucket
        self._clock = clock if clock is not None else bucket.clock
        self._max_wait = float(max_wait)
        self.stats = stats if stats is not None else RequestStats()

    def request(self, request: Request) -> Response:
        """Wait for a token, send the request and record the result."""
        self._acquire()
        response = self._transport.send(request)
        self.stats.record_sent()
        return response

    def get(
        self,
        url: str,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Send a GET request."""
        return self.request(Request("GET", url, dict(headers or {})))

    def post(self, url: str, body: str, headers: Mapping[str, str] | None = None) -> Response:
        """Send a POST request."""
        return self.request(Request("POST", url, dict(headers or {}), body))

    def _acquire(self) -> None:
        if self._bucket.available() >= 1.0:
            if self._bucket.try_acquire(1.0):
                return

        delay = self._bucket.time_until(1.0)
        if delay > self._max_wait:
            self.stats.record_throttled()
            raise RateLimitExceeded(delay, self._max_wait)

        if delay > 0:
            self.stats.record_wait(delay)
            self._clock.sleep(delay)

        if not self._bucket.try_acquire(1.0):
            self.stats.record_throttled()
            raise RateLimitExceeded(0.0, self._max_wait)
