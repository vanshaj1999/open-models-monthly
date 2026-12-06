from ttlbox import ManualClock, TTLCache


def make_cache(ttl: float = 10.0, capacity: int = 8) -> tuple[TTLCache, ManualClock]:
    clock = ManualClock()
    return TTLCache(ttl=ttl, capacity=capacity, clock=clock), clock


def test_a_read_does_not_extend_the_lifetime():
    cache, clock = make_cache()
    cache.set("token", "abc")
    clock.advance(5)
    assert cache.get("token") == "abc"
    clock.advance(5.01)
    assert cache.get("token") is None


def test_repeated_reads_do_not_extend_the_lifetime():
    cache, clock = make_cache(ttl=6.0)
    cache.set("token", "abc")
    for _ in range(5):
        clock.advance(1)
        assert cache.get("token") == "abc"
    clock.advance(1.01)
    assert cache.get("token") is None


def test_expired_entry_is_dropped_on_read():
    cache, clock = make_cache()
    cache.set("token", "abc")
    clock.advance(5)
    assert cache.get("token") == "abc"
    clock.advance(6)
    assert cache.get("token") is None
    assert len(cache) == 0


def test_a_late_read_does_not_resurrect_the_entry():
    cache, clock = make_cache(ttl=8.0)
    cache.set("token", "abc")
    clock.advance(7.9)
    assert cache.get("token") == "abc"
    clock.advance(0.2)
    assert cache.get("token") is None


def test_writing_again_starts_a_new_lifetime():
    cache, clock = make_cache(ttl=5.0)
    cache.set("token", "old")
    clock.advance(4)
    cache.set("token", "new")
    clock.advance(3)
    assert cache.get("token") == "new"
    clock.advance(2.01)
    assert cache.get("token") is None
