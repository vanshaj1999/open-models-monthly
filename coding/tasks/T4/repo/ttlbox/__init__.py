"""A tiny TTL plus LRU cache with an injectable clock."""

from .cache import TTLCache
from .clock import Clock, ManualClock, monotonic
from .entry import Entry

__all__ = ["Clock", "Entry", "ManualClock", "TTLCache", "monotonic"]
