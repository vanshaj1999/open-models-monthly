import pytest

from fetchkit import (
    ManualClock,
    RateLimitExceeded,
    RateLimitedClient,
    RecordingTransport,
    TokenBucket,
)


def test_available_refills_from_the_injected_clock():
    clock = ManualClock(1_000_000_000.0)
    bucket = TokenBucket(rate=2, capacity=5, clock=clock)
    assert bucket.try_acquire(5)
    clock.advance(1.0)
    assert bucket.available() == pytest.approx(2.0)


def test_refill_keeps_the_fractional_part_of_a_token():
    clock = ManualClock(100.0)
    bucket = TokenBucket(rate=4, capacity=10, clock=clock)
    assert bucket.try_acquire(10, now=100.0)

    assert bucket.available(now=101.3) == pytest.approx(5.2)
    assert bucket.try_acquire(5, now=101.3)
    assert bucket.try_acquire(1, now=101.5)


def test_time_until_accounts_for_partial_tokens():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=3, capacity=3, clock=clock)
    assert bucket.try_acquire(3, now=0.0)
    clock.advance(0.5)
    assert bucket.time_until(2, now=clock.now()) == pytest.approx(1.0 / 6.0)


def test_client_waits_on_the_clock_it_was_given():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=2, capacity=2, clock=clock)
    assert bucket.try_acquire(2, now=0.0)
    clock.advance(0.25)

    transport = RecordingTransport(clock)
    client = RateLimitedClient(transport, bucket, clock=clock, max_wait=2.0)
    response = client.get("https://example.test/slow")

    assert response.ok
    assert len(clock.sleeps) == 1
    assert clock.sleeps[0] == pytest.approx(0.25)
    assert transport.requests[0][0] == pytest.approx(0.5)
    assert client.stats.waited == pytest.approx(0.25)


def test_idle_bucket_fills_up_to_capacity():
    clock = ManualClock(1_000_000_000.0)
    bucket = TokenBucket(rate=2, capacity=5, clock=clock)
    assert bucket.try_acquire(5)
    clock.advance(100.0)
    assert bucket.available() == pytest.approx(5.0)
    for _ in range(5):
        assert bucket.try_acquire(1)


def test_client_rejects_with_the_injected_clock():
    clock = ManualClock(0.0)
    bucket = TokenBucket(rate=1, capacity=1, clock=clock)
    assert bucket.try_acquire(1, now=0.0)
    clock.advance(0.1)

    transport = RecordingTransport(clock)
    client = RateLimitedClient(transport, bucket, clock=clock, max_wait=0.4)
    with pytest.raises(RateLimitExceeded):
        client.get("https://example.test/rejected")

    assert transport.calls == []
    assert client.stats.throttled == 1
