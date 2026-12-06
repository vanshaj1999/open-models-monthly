import pytest

from templite import (
    ScopeStack,
    TemplateSyntaxError,
    UndefinedVariable,
    render,
)


def test_nested_loop_with_the_same_name_restores_the_outer_value():
    template = (
        "{% for x in outer %}"
        "{% for x in inner %}{{ x }}{% endfor %}{{ x }};"
        "{% endfor %}"
    )
    assert render(template, {"outer": [1, 2], "inner": ["a", "b"]}) == "ab1;ab2;"


def test_context_value_survives_a_top_level_loop_of_the_same_name():
    template = "{{ x }}|{% for x in items %}{{ x }}{% endfor %}|{{ x }}"
    assert render(template, {"x": "outer", "items": [1, 2]}) == "outer|12|outer"


def test_loop_renders_falsy_values():
    template = "{% for value in values %}{{ value }}{% endfor %}"
    assert render(template, {"values": [0, 1, 2]}) == "012"


def test_loop_renders_empty_strings():
    template = "{% for value in values %}[{{ value }}]{% endfor %}"
    assert render(template, {"values": ["", "x"]}) == "[][x]"


def test_if_treats_zero_as_a_bound_value():
    template = "{% if flag %}yes{% else %}no{% endif %}"
    assert render(template, {"flag": 0}) == "no"


def test_nested_loop_inside_a_condition_keeps_the_outer_value():
    template = (
        "{% for x in rows %}"
        "{% if x %}"
        "{% for x in cols %}{{ x }}{% endfor %}"
        "{% endif %}"
        "{{ x }};"
        "{% endfor %}"
    )
    assert render(template, {"rows": [1, 2], "cols": ["a", "b"]}) == "ab1;ab2;"


def test_scope_assign_updates_the_nearest_binding():
    stack = ScopeStack({"name": "outer"})
    stack.push()
    stack.assign("name", "changed")
    assert stack.resolve("name") == "changed"
    stack.pop()
    assert stack.resolve("name") == "changed"

    stack.push()
    stack.declare("name", "inner")
    stack.pop()
    assert stack.resolve("name") == "changed"


def test_unclosed_block_is_a_syntax_error():
    with pytest.raises(TemplateSyntaxError):
        render("{% for x in items %}{{ x }}", {"items": [1]})
