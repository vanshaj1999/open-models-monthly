"""Render a parsed template against a context mapping."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from .errors import TemplateError
from .expressions import evaluate, truthy
from .nodes import For, If, Node, Output, Text
from .parser import parse
from .scope import ScopeStack


def render(template: str, context: Mapping[str, Any] | None = None) -> str:
    """Render template source with the given context."""
    return render_nodes(parse(template), context)


def render_nodes(
    nodes: Iterable[Node],
    context: Mapping[str, Any] | None = None,
) -> str:
    """Render an already parsed sequence of nodes."""
    stack = ScopeStack(context)
    output: list[str] = []
    for node in nodes:
        _render_node(node, stack, output)
    return "".join(output)


def stringify(value: Any) -> str:
    """Turn an expression value into template output."""
    if value is None:
        return ""
    return str(value)


def _render_node(node: Node, stack: ScopeStack, output: list[str]) -> None:
    if isinstance(node, Text):
        output.append(node.value)
        return

    if isinstance(node, Output):
        output.append(stringify(evaluate(node.expression, stack)))
        return

    if isinstance(node, For):
        _render_for(node, stack, output)
        return

    if isinstance(node, If):
        _render_if(node, stack, output)
        return

    raise TemplateError(f"unknown node: {type(node).__name__}")


def _render_for(node: For, stack: ScopeStack, output: list[str]) -> None:
    items = evaluate(node.iterable, stack)
    try:
        iterator = iter(items)
    except TypeError:
        raise TemplateError(f"{node.iterable!r} is not iterable") from None

    stack.push()
    try:
        for item in iterator:
            stack.assign(node.name, item)
            for child in node.body:
                _render_node(child, stack, output)
    finally:
        stack.pop()


def _render_if(node: If, stack: ScopeStack, output: list[str]) -> None:
    for branch in node.branches:
        if truthy(evaluate(branch.condition, stack)):
            for child in branch.body:
                _render_node(child, stack, output)
            return
    for child in node.otherwise:
        _render_node(child, stack, output)
