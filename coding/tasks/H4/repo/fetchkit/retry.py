"""Retry a failing operation with capped exponential backoff."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TypeVar

from .clock import Clock, SystemClock
from .errors import FetchError

T = TypeVar("T")


@dataclass
class RetryPolicy:
    """Describe how many times and how patiently to retry."""

    attempts: int = 3
    base_delay: float = 0.5
    max_delay: float = 8.0
    multiplier: float = 2.0
    retry_on: tuple[type[BaseException], ...] = (FetchError,)

    def __post_init__(self) -> None:
        if self.attempts < 1:
            raise ValueError("attempts must be at least one")
        if self.base_delay < 0:
            raise ValueError("base_delay cannot be negative")
        if self.max_delay < self.base_delay:
            raise ValueError("max_delay cannot be below base_delay")
        if self.multiplier < 1:
            raise ValueError("multiplier must be at least one")

    def delay_for(self, attempt: int) -> float:
        """Seconds to wait after a failure on the given zero-based attempt."""
        if attempt < 0:
            raise ValueError("attempt cannot be negative")
        delay = self.base_delay * (self.multiplier ** attempt)
        return min(delay, self.max_delay)


@dataclass
class RetryReport:
    """What happened while running an operation."""

    attempts: int = 0
    failures: list[BaseException] = field(default_factory=list)
    waited: float = 0.0

    @property
    def recovered(self) -> bool:
        """Whether the operation eventually succeeded."""
        return self.attempts > len(self.failures)


def _run(
    operation: Callable[[], T],
    policy: RetryPolicy,
    clock: Clock,
) -> tuple[T, RetryReport]:
    report = RetryReport()
    for attempt in range(policy.attempts):
        report.attempts += 1
        try:
            return operation(), report
        except policy.retry_on as exc:
            report.failures.append(exc)
            if attempt + 1 >= policy.attempts:
                raise
            delay = policy.delay_for(attempt)
            report.waited += delay
            clock.sleep(delay)
    raise RuntimeError("retry loop ended without a result")


def retry_call(
    operation: Callable[[], T],
    policy: RetryPolicy | None = None,
    clock: Clock | None = None,
) -> T:
    """Run ``operation``, retrying matching failures according to ``policy``."""
    value, _ = _run(
        operation,
        policy if policy is not None else RetryPolicy(),
        clock if clock is not None else SystemClock(),
    )
    return value


def retry_with_report(
    operation: Callable[[], T],
    policy: RetryPolicy | None = None,
    clock: Clock | None = None,
) -> tuple[T, RetryReport]:
    """Like :func:`retry_call` but also return the attempt report."""
    return _run(
        operation,
        policy if policy is not None else RetryPolicy(),
        clock if clock is not None else SystemClock(),
    )
