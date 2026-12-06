"""Syntax tree nodes for a small template language."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Node:
    """Common base class for template nodes."""


@dataclass(frozen=True)
class Text(Node):
    """Literal text copied to the output."""

    value: str


@dataclass(frozen=True)
class Output(Node):
    """An expression whose value is written to the output."""

    expression: str


@dataclass(frozen=True)
class For(Node):
    """A loop over an expression, with a local loop variable."""

    name: str
    iterable: str
    body: tuple[Node, ...]


@dataclass(frozen=True)
class ConditionalBranch:
    """One condition and the body rendered when it holds."""

    condition: str
    body: tuple[Node, ...]


@dataclass(frozen=True)
class If(Node):
    """A chain of conditions with an optional fallback body."""

    branches: tuple[ConditionalBranch, ...]
    otherwise: tuple[Node, ...] = ()
