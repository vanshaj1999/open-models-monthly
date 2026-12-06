"""A small in-process cache with a time to live and LRU eviction."""

from __future__ import annotations

import time
from collections import OrderedDict
from collections.abc import Callable, Hashable, Iterator

from .clock import Clock
from .entry import Entry

_UNSET = object()


class TTLCache:
    """Store values for a fixed number of seconds and a fixed capacity.

    Entries expire ``ttl`` seconds after they are written. Reads update the
    recency order used for eviction; the number of live entries never grows
    past ``capacity``.
    """

    def __init__(
        self,
        ttl: float,
        capacity: int = 128,
        clock: Clock | None = None,
    ) -> None:
        if ttl <= 0:
            raise ValueError("ttl must be positive")
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self._ttl = float(ttl)
        self._capacity = int(capacity)
        self._clock: Clock = clock if clock is not None else time.monotonic
        self._entries: OrderedDict[Hashable, Entry] = OrderedDict()
        self.hits = 0
        self.misses = 0

    @property
    def ttl(self) -> float:
        """How long a written entry stays valid, in seconds."""
        return self._ttl

    @property
    def capacity(self) -> int:
        """The largest number of entries the cache may hold."""
        return self._capacity

    def get(self, key: Hashable, default: object = None) -> object:
        """Return the value for ``key`` or ``default`` when it is not live."""
        entry = self._entries.get(key)
        if entry is None:
            self.misses += 1
            return default
        now = self._clock()
        if entry.expired(now):
            del self._entries[key]
            self.misses += 1
            return default
        entry.read(now, self._ttl)
        self._entries.move_to_end(key)
        self.hits += 1
        return entry.value

    def set(self, key: Hashable, value: object) -> None:
        """Store ``value`` under ``key`` for a fresh ``ttl`` window."""
        now = self._clock()
        self._entries[key] = Entry(value, expires_at=now + self._ttl, last_used=now)
        self._entries.move_to_end(key)
        self._evict()

    def get_or_set(self, key: Hashable, factory: Callable[[], object]) -> object:
        """Return a live value, computing and storing one when needed."""
        found = self.get(key, _UNSET)
        if found is not _UNSET:
            return found
        value = factory()
        self.set(key, value)
        return value

    def delete(self, key: Hashable) -> bool:
        """Remove ``key`` and report whether it was present."""
        return self._entries.pop(key, None) is not None

    def clear(self) -> None:
        """Drop every entry, including ones that are still live."""
        self._entries.clear()

    def purge(self) -> int:
        """Remove expired entries and return how many were dropped."""
        now = self._clock()
        stale = [key for key, entry in self._entries.items() if entry.expired(now)]
        for key in stale:
            del self._entries[key]
        return len(stale)

    def keys(self) -> Iterator[Hashable]:
        """Iterate over the stored keys in recency order."""
        return iter(tuple(self._entries))

    def stats(self) -> dict[str, int]:
        """Counters collected since the cache was created."""
        return {"hits": self.hits, "misses": self.misses, "size": len(self._entries)}

    def _evict(self) -> None:
        while len(self._entries) > self._capacity:
            self._entries.popitem(last=False)

    def __len__(self) -> int:
        return len(self._entries)
