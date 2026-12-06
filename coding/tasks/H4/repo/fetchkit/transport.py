"""Small request and response objects plus an in-memory transport."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .clock import Clock


@dataclass(frozen=True)
class Request:
    """An HTTP request without a real network connection."""

    method: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)
    body: str | None = None


@dataclass(frozen=True)
class Response:
    """The result of sending a request."""

    status: int
    body: str = ""
    headers: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300


class Transport(Protocol):
    """Anything that can turn a request into a response."""

    def send(self, request: Request) -> Response:
        """Send one request."""


class RecordingTransport:
    """A transport that remembers when each request arrived."""

    def __init__(
        self,
        clock: Clock | None = None,
        responses: list[Response] | None = None,
    ) -> None:
        self.clock = clock
        self.requests: list[tuple[float, Request]] = []
        self._responses = list(responses or [])

    def send(self, request: Request) -> Response:
        stamp = self.clock.now() if self.clock is not None else 0.0
        self.requests.append((stamp, request))
        if self._responses:
            return self._responses.pop(0)
        return Response(status=200, body="ok")

    @property
    def calls(self) -> list[Request]:
        """The requests in the order they were sent."""
        return [request for _, request in self.requests]
