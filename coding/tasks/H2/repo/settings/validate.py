"""Check a settings mapping against a small expected-shape schema."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .access import MISSING, get

TYPES: dict[str, type | tuple[type, ...]] = {
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "list": list,
    "section": dict,
}


class ValidationError(Exception):
    """Raised when settings do not match the expected shape."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = list(problems)
        summary = "; ".join(self.problems)
        super().__init__(f"invalid settings: {summary}")


def check_value(path: str, value: Any, kind: str) -> str | None:
    """Return a problem description, or ``None`` when the value is fine."""
    expected = TYPES.get(kind)
    if expected is None:
        raise ValueError(f"unknown setting type: {kind!r}")

    if kind in ("integer", "number") and isinstance(value, bool):
        return f"{path} must be a {kind}, got boolean"
    if not isinstance(value, expected):
        return f"{path} must be a {kind}, got {type(value).__name__}"
    return None


def validate(
    settings: Mapping[str, Any],
    schema: Mapping[str, str],
    *,
    allow_extra: bool = True,
) -> None:
    """Validate ``settings`` against ``schema`` and raise on any problem.

    ``schema`` maps dotted paths to one of the names in :data:`TYPES`. With
    ``allow_extra`` set to false, leaves outside the schema are rejected.
    """
    problems: list[str] = []
    for path, kind in schema.items():
        value = get(settings, path, MISSING)
        if value is MISSING:
            problems.append(f"{path} is missing")
            continue
        problem = check_value(path, value, kind)
        if problem is not None:
            problems.append(problem)

    if not allow_extra:
        from .flatten import flatten

        known = set(schema)
        for path in flatten(settings):
            if path not in known:
                problems.append(f"{path} is not allowed")

    if problems:
        raise ValidationError(problems)


def validate_or_default(
    settings: Mapping[str, Any],
    schema: Mapping[str, str],
    fallback: Mapping[str, Any],
) -> Mapping[str, Any]:
    """Return ``settings`` when valid, otherwise the fallback mapping."""
    try:
        validate(settings, schema)
    except ValidationError:
        return fallback
    return settings
