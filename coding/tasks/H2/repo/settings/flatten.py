"""Convert between nested settings and dotted paths."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

SEPARATOR = "."


def flatten(settings: Mapping[str, Any], prefix: str = "") -> dict[str, Any]:
    """Turn nested settings into a mapping of dotted paths to leaves.

    Sections themselves are not included; only values that are not mappings
    appear in the result. An empty section therefore contributes no keys.
    """
    flat: dict[str, Any] = {}
    for key, value in settings.items():
        path = f"{prefix}{SEPARATOR}{key}" if prefix else str(key)
        if isinstance(value, Mapping):
            flat.update(flatten(value, path))
        else:
            flat[path] = value
    return flat


def unflatten(values: Mapping[str, Any]) -> dict[str, Any]:
    """Rebuild nested settings from a mapping of dotted paths."""
    tree: dict[str, Any] = {}
    for path, value in values.items():
        parts = str(path).split(SEPARATOR)
        if any(not part for part in parts):
            raise ValueError(f"invalid settings path: {path!r}")
        current = tree
        for part in parts[:-1]:
            existing = current.get(part)
            if existing is None:
                existing = {}
                current[part] = existing
            if not isinstance(existing, dict):
                raise ValueError(f"path conflicts with a value: {path!r}")
            current = existing
        if parts[-1] in current:
            raise ValueError(f"duplicate settings path: {path!r}")
        current[parts[-1]] = value
    return tree


def differences(
    left: Mapping[str, Any],
    right: Mapping[str, Any],
) -> dict[str, tuple[Any, Any]]:
    """Return dotted paths whose leaf values differ between two mappings.

    Each entry maps a path to ``(left_value, right_value)``. Paths present in
    only one side use ``None`` for the missing side.
    """
    left_flat = flatten(left)
    right_flat = flatten(right)
    changed: dict[str, tuple[Any, Any]] = {}
    for path in sorted(set(left_flat) | set(right_flat)):
        before = left_flat.get(path)
        after = right_flat.get(path)
        if before != after:
            changed[path] = (before, after)
    return changed


def prefix_keys(settings: Mapping[str, Any], prefix: str) -> dict[str, Any]:
    """Return the leaves under ``prefix`` with the prefix removed."""
    start = f"{prefix}{SEPARATOR}"
    picked = {
        path[len(start):]: value
        for path, value in flatten(settings).items()
        if path.startswith(start)
    }
    return unflatten(picked)


def paths(settings: Mapping[str, Any]) -> list[str]:
    """Return every leaf path in sorted order."""
    return sorted(flatten(settings))
