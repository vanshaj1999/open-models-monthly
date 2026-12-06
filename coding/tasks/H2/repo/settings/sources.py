"""Read settings layers from files and environment variables."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

DEFAULT_PREFIX = "APP"


class ConfigError(Exception):
    """Raised when a settings source cannot be read."""


def read_file(path: str | Path) -> dict[str, Any]:
    """Read a JSON or TOML settings document from ``path``."""
    source = Path(path)
    try:
        text = source.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"cannot read settings file: {source}") from exc

    if source.suffix.lower() == ".toml":
        import tomllib

        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            raise ConfigError(f"invalid TOML in {source}") from exc
    else:
        try:
            data = json.loads(text or "{}")
        except json.JSONDecodeError as exc:
            raise ConfigError(f"invalid JSON in {source}") from exc

    if not isinstance(data, dict):
        raise ConfigError(f"settings file must contain an object: {source}")
    return data


def read_env(
    environ: Mapping[str, str] | None = None,
    prefix: str = DEFAULT_PREFIX,
) -> dict[str, Any]:
    """Collect ``PREFIX_SECTION__KEY`` variables into a nested mapping.

    Double underscores separate path segments and values are decoded as
    JSON when they look like a number, boolean, null, array or object.
    """
    source = os.environ if environ is None else environ
    start = f"{prefix}_"
    tree: dict[str, Any] = {}

    for name, raw in source.items():
        if not name.startswith(start):
            continue
        path = name[len(start):].lower().split("__")
        if any(not part for part in path):
            raise ConfigError(f"invalid environment setting: {name}")
        _assign(tree, path, parse_env_value(raw), name)
    return tree


def parse_env_value(raw: str) -> Any:
    """Decode an environment value without losing plain strings."""
    text = raw.strip()
    if text == "":
        return ""
    lowered = text.lower()
    if lowered in ("true", "false"):
        return lowered == "true"
    if lowered in ("null", "none"):
        return None
    if text[0] in '[{"-' or text[0].isdigit():
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
    return text


def _assign(tree: dict[str, Any], path: list[str], value: Any, source: str) -> None:
    current = tree
    for part in path[:-1]:
        existing = current.get(part)
        if existing is None:
            existing = {}
            current[part] = existing
        if not isinstance(existing, dict):
            raise ConfigError(f"conflicting environment setting: {source}")
        current = existing

    key = path[-1]
    if key in current:
        raise ConfigError(f"duplicate environment setting: {source}")
    current[key] = value
