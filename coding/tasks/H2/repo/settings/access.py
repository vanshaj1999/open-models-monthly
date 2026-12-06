"""Read values out of a settings mapping."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

MISSING = object()


def get(settings: Mapping[str, Any], path: str, default: Any = MISSING) -> Any:
    """Read a dotted path such as ``"http.headers.accept"``."""
    current: Any = settings
    for part in path.split("."):
        if not isinstance(current, Mapping) or part not in current:
            if default is MISSING:
                raise KeyError(f"missing setting: {path}")
            return default
        current = current[part]
    return current


def require(settings: Mapping[str, Any], path: str) -> Any:
    """Read a dotted path and fail when it is absent."""
    return get(settings, path)


def section(settings: Mapping[str, Any], name: str) -> dict[str, Any]:
    """Return a nested settings section as a plain dictionary."""
    value = get(settings, name)
    if not isinstance(value, Mapping):
        raise TypeError(f"setting is not a section: {name}")
    return dict(value)


def as_list(settings: Mapping[str, Any], path: str) -> list[Any]:
    """Read a setting that must contain a list."""
    value = get(settings, path)
    if not isinstance(value, list):
        raise TypeError(f"setting is not a list: {path}")
    return list(value)


def enabled(settings: Mapping[str, Any], path: str) -> bool:
    """Read a boolean feature switch."""
    value = get(settings, path)
    if not isinstance(value, bool):
        raise TypeError(f"setting is not a boolean: {path}")
    return value
