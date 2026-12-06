import pytest

from fetchkit import (
    ManualClock,
    RateLimitExceeded,
    RateLimitedClient,
    RecordingTransport,
    RetryPolicy,
    TokenBucket,
    TransportError,
    retry_with_report,
)


def test_bucket_starts_full_and_drains():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=2, capacity=2, clock=clock)
    assert bucket.try_acquire(1) is True
    assert bucket.try_acquire(1) is True
    assert bucket.try_acquire(1) is False


def test_bucket_refills_whole_tokens_at_an_explicit_time():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=2, capacity=2, clock=clock)
    assert bucket.try_acquire(2, now=clock.now())
    clock.advance(1.0)
    assert bucket.available(now=clock.now()) == 2.0
    assert bucket.try_acquire(2, now=clock.now())


def test_time_until_for_a_whole_token():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=2, capacity=2, clock=clock)
    assert bucket.try_acquire(2, now=clock.now())
    assert bucket.time_until(2, now=clock.now()) == 1.0


def test_client_sends_when_a_token_is_available():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=1, capacity=2, clock=clock)
    transport = RecordingTransport(clock)
    client = RateLimitedClient(transport, bucket, clock=clock)
    response = client.get("https://example.test/one")
    assert response.status == 200
    assert [request.url for request in transport.calls] == [
        "https://example.test/one"
    ]
    assert client.stats.sent == 1


def test_client_waits_for_a_token_on_a_fake_clock():
    clock = ManualClock(1_000_000_000.0)
    bucket = TokenBucket(rate=1, capacity=1, clock=clock)
    assert bucket.try_acquire(1, now=clock.now())
    transport = RecordingTransport(clock)
    client = RateLimitedClient(transport, bucket, clock=clock, max_wait=2.0)

    response = client.get("https://example.test/two")
    assert response.ok
    assert clock.sleeps == (1.0,)
    assert transport.requests[0][0] == clock.now()
    assert client.stats.waited == 1.0


def test_client_rejects_a_wait_longer_than_allowed():
    clock = ManualClock(1_000_000_000.0)
    bucket = TokenBucket(rate=1, capacity=1, clock=clock)
    assert bucket.try_acquire(1, now=clock.now())
    transport = RecordingTransport(clock)
    client = RateLimitedClient(transport, bucket, clock=clock, max_wait=0.5)

    with pytest.raises(RateLimitExceeded):
        client.get("https://example.test/three")
    assert transport.calls == []
    assert client.stats.throttled == 1


def test_acquiring_more_than_capacity_is_invalid():
    bucket = TokenBucket(rate=1, capacity=2, clock=ManualClock())
    with pytest.raises(ValueError):
        bucket.try_acquire(3)


def test_retry_waits_between_failed_attempts():
    clock = ManualClock()
    outcomes = [TransportError("down"), TransportError("still down"), "ok"]

    def operation():
        result = outcomes.pop(0)
        if isinstance(result, BaseException):
            raise result
        return result

    policy = RetryPolicy(attempts=3, base_delay=0.25, max_delay=4.0)
    value, report = retry_with_report(operation, policy, clock=clock)
    assert value == "ok"
    assert report.attempts == 3
    assert report.recovered is True
    assert clock.sleeps == (0.25, 0.5)
    assert report.waited == 0.75
