"""Run the tasks of a graph in dependency order."""

from __future__ import annotations

from collections.abc import Callable

from .graph import TaskGraph, UnknownTask
from .order import topological_order

TaskAction = Callable[[str], object]


def check_dependencies(graph: TaskGraph) -> None:
    """Reject graphs that depend on tasks which were never registered."""
    missing = graph.missing()
    if missing:
        raise UnknownTask(", ".join(missing))


def plan(graph: TaskGraph) -> list[str]:
    """The order in which the tasks would run."""
    check_dependencies(graph)
    return topological_order(graph)


def run(graph: TaskGraph, action: TaskAction) -> list[object]:
    """Run every task once and collect what ``action`` returns."""
    results: list[object] = []
    for name in plan(graph):
        results.append(action(name))
    return results


class TaskRunner:
    """Bind a graph and an action together for repeated runs."""

    def __init__(self, graph: TaskGraph, action: TaskAction) -> None:
        self.graph = graph
        self.action = action
        self.executed: list[str] = []

    def run(self) -> list[object]:
        """Run the graph and remember which tasks were executed."""
        self.executed = []
        results: list[object] = []
        for name in plan(self.graph):
            self.executed.append(name)
            results.append(self.action(name))
        return results
