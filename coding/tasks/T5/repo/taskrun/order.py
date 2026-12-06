"""Linearise a task graph so dependencies run first."""

from __future__ import annotations

from .graph import TaskGraph


class CycleError(ValueError):
    """Raised when the dependencies cannot be linearised."""


def topological_order(graph: TaskGraph) -> list[str]:
    """Return every task once, with its dependencies ahead of it."""
    order: list[str] = []
    done: set[str] = set()
    path: set[str] = set()

    def walk(name: str) -> None:
        if name in done:
            return
        done.add(name)
        path.add(name)
        for dependency in graph.dependencies(name):
            if dependency in done:
                continue
            if dependency in path:
                raise CycleError(f"dependency cycle through {dependency}")
            walk(dependency)
        path.discard(name)
        order.append(name)

    for name in graph.names():
        walk(name)
    return order
