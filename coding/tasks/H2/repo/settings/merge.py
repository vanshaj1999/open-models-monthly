"""Merge settings layers into a single mapping."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def deep_merge(
    base: dict[str, Any],
    override: Mapping[str, Any],
    *,
    lists: str = "replace",
) -> dict[str, Any]:
    """Merge ``override`` into ``base`` and return the merged mapping.

    Nested mappings are merged key by key. A list supplied by ``override``
    replaces the existing list, or is appended to it when ``lists`` is
    ``"append"``. Neither input is modified by the merge.
    """
    if lists not in ("replace", "append"):
        raise ValueError(f"unknown list strategy: {lists!r}")

    for key, value in override.items():
        current = base.get(key)
        if isinstance(value, Mapping) and isinstance(current, Mapping):
            deep_merge(current, value, lists=lists)
        elif isinstance(value, list) and isinstance(current, list) and lists == "append":
            base[key] = list(current) + list(value)
        else:
            base[key] = value
    return base
