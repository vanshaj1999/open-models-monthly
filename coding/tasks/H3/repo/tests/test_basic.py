import pytest

from templite import ScopeStack, UndefinedVariable, render


def test_text_and_expressions():
    assert render("Hello {{ user.name }}!", {"user": {"name": "Ada"}}) == "Hello Ada!"


def test_if_elif_else():
    template = "{% if n > 2 %}big{% elif n == 2 %}two{% else %}small{% endif %}"
    assert render(template, {"n": 3}) == "big"
    assert render(template, {"n": 2}) == "two"
    assert render(template, {"n": 1}) == "small"


def test_for_loop_renders_each_item():
    template = "{% for item in items %}<{{ item }}>{% endfor %}"
    assert render(template, {"items": ["a", "b"]}) == "<a><b>"


def test_nested_loops_with_different_names():
    template = (
        "{% for row in rows %}"
        "{% for cell in row %}{{ cell }}{% endfor %};"
        "{% endfor %}"
    )
    assert render(template, {"rows": [[1, 2], [3, 4]]}) == "12;34;"


def test_outer_names_are_visible_inside_a_loop():
    template = "{% for item in items %}{{ prefix }}-{{ item }} {% endfor %}"
    assert render(template, {"items": ["a", "b"], "prefix": "x"}) == "x-a x-b "


def test_missing_name_raises():
    with pytest.raises(UndefinedVariable):
        render("{{ missing }}", {})


def test_scope_stack_declares_in_the_inner_frame():
    stack = ScopeStack({"name": "outer"})
    stack.push()
    stack.declare("name", "inner")
    assert stack.resolve("name") == "inner"
    assert stack.depth == 2
    stack.pop()
    assert stack.resolve("name") == "outer"
