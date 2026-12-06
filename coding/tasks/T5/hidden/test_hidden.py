import pytest

from taskrun import CycleError, TaskGraph, TaskRunner, run, topological_order


def test_cycle_not_including_the_first_task_is_reported():
    graph = TaskGraph()
    graph.add("setup")
    graph.add("build", depends_on=["compile"])
    graph.add("compile", depends_on=["build"])
    graph.add("ship", depends_on=["build"])
    with pytest.raises(CycleError):
        topological_order(graph)


def test_cycle_in_a_later_branch_is_reported():
    graph = TaskGraph()
    graph.add("setup")
    graph.add("docs", depends_on=["render"])
    graph.add("render", depends_on=["publish"])
    graph.add("publish", depends_on=["render"])
    with pytest.raises(CycleError):
        topological_order(graph)


def test_self_dependency_is_reported():
    graph = TaskGraph()
    graph.add("collect")
    graph.add("archive", depends_on=["archive"])
    with pytest.raises(CycleError):
        topological_order(graph)


def test_runner_executes_nothing_when_a_cycle_exists():
    graph = TaskGraph()
    graph.add("setup")
    graph.add("build", depends_on=["compile"])
    graph.add("compile", depends_on=["build"])
    executed = []

    runner = TaskRunner(graph, lambda name: executed.append(name))
    with pytest.raises(CycleError):
        runner.run()
    assert executed == []
    assert runner.executed == []


def test_run_does_not_start_a_partial_cycle():
    graph = TaskGraph()
    graph.add("one")
    graph.add("two", depends_on=["three"])
    graph.add("three", depends_on=["two"])
    with pytest.raises(CycleError):
        run(graph, lambda name: name)
