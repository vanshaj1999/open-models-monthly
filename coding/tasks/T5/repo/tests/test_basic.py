import pytest

from taskrun import TaskGraph, UnknownTask, plan, run, topological_order


def chain() -> TaskGraph:
    graph = TaskGraph()
    graph.add("build")
    graph.add("test", depends_on=["build"])
    graph.add("ship", depends_on=["test"])
    return graph


def test_chain_runs_dependencies_first():
    assert topological_order(chain()) == ["build", "test", "ship"]


def test_diamond_graph_orders_shared_dependency_first():
    graph = TaskGraph()
    graph.add("deps")
    graph.add("left", depends_on=["deps"])
    graph.add("right", depends_on=["deps"])
    graph.add("bundle", depends_on=["left", "right"])
    order = topological_order(graph)
    assert order.index("deps") < order.index("left") < order.index("bundle")
    assert order.index("deps") < order.index("right") < order.index("bundle")


def test_duplicate_dependencies_are_listed_once():
    graph = TaskGraph()
    graph.add("a")
    graph.add("b", depends_on=["a", "a"])
    assert graph.dependencies("b") == ("a",)
    assert topological_order(graph) == ["a", "b"]


def test_run_reports_action_results_in_order():
    seen = []

    def action(name):
        seen.append(name)
        return name.upper()

    assert run(chain(), action) == ["BUILD", "TEST", "SHIP"]
    assert seen == ["build", "test", "ship"]


def test_unknown_dependency_is_rejected():
    graph = TaskGraph()
    graph.add("ship", depends_on=["build"])
    with pytest.raises(UnknownTask):
        plan(graph)


def test_empty_graph_has_no_order():
    assert topological_order(TaskGraph()) == []
