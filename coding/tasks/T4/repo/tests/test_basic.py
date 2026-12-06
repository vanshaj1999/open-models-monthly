from ttlbox import ManualClock, TTLCache


def make_cache(ttl: float = 10.0, capacity: int = 4) -> tuple[TTLCache, ManualClock]:
    clock = ManualClock()
    return TTLCache(ttl=ttl, capacity=capacity, clock=clock), clock


def test_get_returns_a_value_inside_the_ttl():
    cache, clock = make_cache()
    cache.set("a", 1)
    clock.advance(4)
    assert cache.get("a") == 1


def test_entry_expires_after_the_ttl():
    cache, clock = make_cache()
    cache.set("a", 1)
    clock.advance(10)
    assert cache.get("a") is None


def test_missing_key_returns_the_default():
    cache, _ = make_cache()
    assert cache.get("nope", "fallback") == "fallback"


def test_reading_refreshes_recency_for_eviction():
    cache, clock = make_cache(capacity=2)
    cache.set("a", 1)
    cache.set("b", 2)
    clock.advance(1)
    assert cache.get("a") == 1
    cache.set("c", 3)
    assert cache.get("a") == 1
    assert cache.get("b") is None
    assert cache.get("c") == 3


def test_get_or_set_only_computes_once():
    cache, _ = make_cache()
    calls = []

    def factory():
        calls.append(1)
        return "value"

    assert cache.get_or_set("k", factory) == "value"
    assert cache.get_or_set("k", factory) == "value"
    assert calls == [1]


def test_purge_reports_expired_entries():
    cache, clock = make_cache()
    cache.set("a", 1)
    cache.set("b", 2)
    clock.advance(10)
    assert cache.purge() == 2
    assert len(cache) == 0
