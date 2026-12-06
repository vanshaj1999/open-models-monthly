"""Evaluate the expressions used by template tags."""

from __future__ import annotations

import ast
from collections.abc import Mapping
from functools import lru_cache
from typing import Any

from .errors import TemplateSyntaxError, UndefinedVariable
from .scope import ScopeStack

_ALLOWED = (
    ast.Expression,
    ast.Constant,
    ast.Name,
    ast.Load,
    ast.Attribute,
    ast.Subscript,
    ast.List,
    ast.Tuple,
    ast.BoolOp,
    ast.And,
    ast.Or,
    ast.UnaryOp,
    ast.Not,
    ast.USub,
    ast.UAdd,
    ast.Compare,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.In,
    ast.NotIn,
    ast.BinOp,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Mod,
    ast.IfExp,
)


@lru_cache(maxsize=256)
def compile_expression(source: str) -> ast.expr:
    """Compile a template expression, rejecting anything outside the subset."""
    try:
        parsed = ast.parse(source, mode="eval")
    except SyntaxError as exc:
        raise TemplateSyntaxError(f"invalid expression: {source}") from exc

    for node in ast.walk(parsed):
        if not isinstance(node, _ALLOWED):
            raise TemplateSyntaxError(f"unsupported expression: {source}")
    return parsed.body


def evaluate(source: str, scope: ScopeStack) -> Any:
    """Evaluate ``source`` against the current scope."""
    return _eval(compile_expression(source), scope)


def truthy(value: Any) -> bool:
    """The template language's truth test."""
    return bool(value)


def _eval(node: ast.expr, scope: ScopeStack) -> Any:
    if isinstance(node, ast.Constant):
        return node.value

    if isinstance(node, ast.Name):
        return scope.resolve(node.id)

    if isinstance(node, ast.Attribute):
        base = _eval(node.value, scope)
        return _member(base, node.attr)

    if isinstance(node, ast.Subscript):
        base = _eval(node.value, scope)
        key = _eval(node.slice, scope)
        return _member(base, key)

    if isinstance(node, ast.List):
        return [_eval(item, scope) for item in node.elts]

    if isinstance(node, ast.Tuple):
        return tuple(_eval(item, scope) for item in node.elts)

    if isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            value: Any = True
            for item in node.values:
                value = _eval(item, scope)
                if not value:
                    return value
            return value
        value = False
        for item in node.values:
            value = _eval(item, scope)
            if value:
                return value
        return value

    if isinstance(node, ast.UnaryOp):
        operand = _eval(node.operand, scope)
        if isinstance(node.op, ast.Not):
            return not operand
        if isinstance(node.op, ast.USub):
            return -operand
        return +operand

    if isinstance(node, ast.Compare):
        left = _eval(node.left, scope)
        for operator, comparator in zip(node.ops, node.comparators):
            right = _eval(comparator, scope)
            if not _compare(operator, left, right):
                return False
            left = right
        return True

    if isinstance(node, ast.BinOp):
        left = _eval(node.left, scope)
        right = _eval(node.right, scope)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        return left % right

    if isinstance(node, ast.IfExp):
        if truthy(_eval(node.test, scope)):
            return _eval(node.body, scope)
        return _eval(node.orelse, scope)

    raise TemplateSyntaxError(f"unsupported expression node: {type(node).__name__}")


def _member(value: Any, key: Any) -> Any:
    if isinstance(value, Mapping):
        if key in value:
            return value[key]
        raise UndefinedVariable(str(key))
    if isinstance(value, (list, tuple, str)) and isinstance(key, int):
        try:
            return value[key]
        except IndexError:
            raise UndefinedVariable(str(key)) from None
    try:
        return getattr(value, key)
    except (AttributeError, TypeError):
        raise UndefinedVariable(str(key)) from None


def _compare(operator: ast.cmpop, left: Any, right: Any) -> bool:
    if isinstance(operator, ast.Eq):
        return left == right
    if isinstance(operator, ast.NotEq):
        return left != right
    if isinstance(operator, ast.Lt):
        return left < right
    if isinstance(operator, ast.LtE):
        return left <= right
    if isinstance(operator, ast.Gt):
        return left > right
    if isinstance(operator, ast.GtE):
        return left >= right
    if isinstance(operator, ast.In):
        return left in right
    if isinstance(operator, ast.NotIn):
        return left not in right
    raise TemplateSyntaxError(f"unsupported comparison: {type(operator).__name__}")
