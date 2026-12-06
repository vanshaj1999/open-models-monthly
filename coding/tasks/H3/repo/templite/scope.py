"""The stack of variable frames used while rendering."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .errors import ScopeError, UndefinedVariable


class ScopeStack:
    """A stack of variable frames, innermost frame last.

    A frame is created for each loop body. Names declared in the innermost
    frame disappear when that frame is popped; names assigned with
    :meth:`assign` update the nearest frame that already defines them.
    """

    def __init__(self, initial: Mapping[str, Any] | None = None) -> None:
        self._frames: list[dict[str, Any]] = [dict(initial or {})]

    @property
    def depth(self) -> int:
        """The number of active frames, including the root frame."""
        return len(self._frames)

    def push(self, variables: Mapping[str, Any] | None = None) -> None:
        """Add a new innermost frame."""
        self._frames.append(dict(variables or {}))

    def pop(self) -> dict[str, Any]:
        """Remove and return the innermost frame."""
        if len(self._frames) == 1:
            raise ScopeError("cannot pop the root frame")
        return self._frames.pop()

    def declare(self, name: str, value: Any) -> None:
        """Bind ``name`` in the innermost frame."""
        self._frames[-1][name] = value

    def assign(self, name: str, value: Any) -> None:
        """Update the nearest frame that already binds ``name``.

        When no frame binds the name, it is declared in the innermost frame.
        """
        for frame in reversed(self._frames):
            if name in frame:
                frame[name] = value
                return
        self._frames[-1][name] = value

    def resolve(self, name: str) -> Any:
        """Look ``name`` up from the innermost frame outwards."""
        for frame in reversed(self._frames):
            if frame.get(name):
                return frame[name]
        raise UndefinedVariable(name)

    def snapshot(self) -> dict[str, Any]:
        """All visible bindings, with inner frames taking precedence."""
        visible: dict[str, Any] = {}
        for frame in self._frames:
            visible.update(frame)
        return visible
