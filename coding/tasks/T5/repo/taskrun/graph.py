"""A named task graph with dependency edges."""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Iterable, Iterator


class UnknownTask(KeyError):
    """Raised when a dependency names a task that was never added."""


class TaskGraph:
    """Tasks and the tasks each one depends on."""

    def __init__(self) -> None:
        self._dependencies: dict[str, tuple[str, ...]] = OrderedDict()

    def add(self, name: str, *, depends_on: Iterable[str] = ()) -> None:
        """Register a task, keeping the order in which tasks are added."""
        if not name or not name.strip():
            raise ValueError("a task needs a name")
        if name in self._dependencies:
            raise ValueError(f"task already added: {name}")
        dependencies = tuple(dict.fromkeys(depends_on))
        self._dependencies[name] = dependencies

    def dependencies(self, name: str) -> tuple[str, ...]:
        """The tasks that must run before ``name``."""
        try:
            return self._dependencies[name]
        except KeyError:
            raise UnknownTask(name) from None

    def dependents(self, name: str) -> tuple[str, ...]:
        """The tasks that list ``name`` as a dependency."""
        return tuple(
            task
            for task, dependencies in self._dependencies.items()
            if name in dependencies
        )

    def names(self) -> tuple[str, ...]:
        """Every task in the order it was added."""
        return tuple(self._dependencies)

    def roots(self) -> list[str]:
        """Tasks that depend on nothing."""
        return [name for name, deps in self._dependencies.items() if not deps]

    def missing(self) -> list[str]:
        """Dependency names that were never registered as tasks."""
        found: list[str] = []
        for dependencies in self._dependencies.values():
            for dependency in dependencies:
                if dependency not in self._dependencies and dependency not in found:
                    found.append(dependency)
        return found

    def __contains__(self, name: object) -> bool:
        return name in self._dependencies

    def __iter__(self) -> Iterator[str]:
        return iter(self._dependencies)

    def __len__(self) -> int:
        return len(self._dependencies)
