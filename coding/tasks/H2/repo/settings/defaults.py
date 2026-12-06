"""Default settings shipped with the app."""

from __future__ import annotations

import copy
from typing import Any

DEFAULT_SETTINGS: dict[str, Any] = {
    "app": {
        "name": "studio",
        "debug": False,
        "workers": 2,
        "log_level": "info",
    },
    "http": {
        "timeout": 5.0,
        "retries": 1,
        "headers": {
            "accept": "application/json",
            "user_agent": "studio/1.0",
        },
    },
    "plugins": ["core"],
    "hosts": ["localhost"],
    "features": {
        "search": False,
        "export": True,
        "beta": [],
    },
}


def default_settings() -> dict[str, Any]:
    """Return a fresh copy of the built-in defaults."""
    return copy.deepcopy(DEFAULT_SETTINGS)
