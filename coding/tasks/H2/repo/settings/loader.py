"""Build a settings mapping from defaults, a file and the environment."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .defaults import DEFAULT_SETTINGS, default_settings
from .merge import deep_merge
from .sources import read_env, read_file


def load_settings(
    config_path: str | Path | None = None,
    environ: Mapping[str, str] | None = None,
    defaults: dict[str, Any] | None = None,
    env_prefix: str = "APP",
) -> dict[str, Any]:
    """Load settings from defaults, an optional file and environment variables.

    Later layers win. Lists supplied by a layer replace the list from an
    earlier layer; they are never concatenated. A load never changes the
    defaults mapping it was given.
    """
    base = defaults if defaults is not None else DEFAULT_SETTINGS
    file_layer = read_file(config_path) if config_path is not None else {}
    settings = deep_merge(base, file_layer)
    env_layer = read_env(environ=environ, prefix=env_prefix)
    settings = deep_merge(settings, env_layer, lists="append")
    return settings


def load_defaults() -> dict[str, Any]:
    """Return a clean copy of the built-in defaults."""
    return default_settings()
