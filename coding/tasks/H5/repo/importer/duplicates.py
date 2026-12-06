"""Detect rows that share the same key fields."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .errors import DuplicateError


@dataclass(frozen=True)
class Duplicate:
    """Two row positions that resolve to the same key."""

    first: int
    second: int
    key: tuple[Any, ...]


def _key_part(value: Any) -> Any:
    return str(value)


def row_key(row: Mapping[str, Any], fields: Sequence[str]) -> tuple[Any, ...]:
    """Build a comparison key from ``fields`` in the requested order."""
    return tuple(_key_part(row.get(field, "")) for field in fields)


def find_duplicates(
    rows: Sequence[Mapping[str, Any]],
    fields: Sequence[str],
) -> list[Duplicate]:
    """Return every row after the first one that repeats a key."""
    if not fields:
        return []
    seen: dict[tuple[Any, ...], int] = {}
    duplicates: list[Duplicate] = []
    for index, row in enumerate(rows):
        key = row_key(row, fields)
        if key in seen:
            duplicates.append(Duplicate(first=seen[key], second=index, key=key))
        else:
            seen[key] = index
    return duplicates


def require_unique(
    rows: Sequence[Mapping[str, Any]],
    fields: Sequence[str],
) -> None:
    """Raise :class:`DuplicateError` when any key repeats."""
    duplicates = find_duplicates(rows, fields)
    if duplicates:
        raise DuplicateError(f"{len(duplicates)} duplicate key(s) found")
