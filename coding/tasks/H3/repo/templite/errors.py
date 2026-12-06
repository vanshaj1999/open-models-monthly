"""Exceptions raised by the template engine."""

from __future__ import annotations


class TemplateError(Exception):
    """Base class for template failures."""


class TemplateSyntaxError(TemplateError):
    """Raised when a template cannot be parsed."""


class UndefinedVariable(TemplateError):
    """Raised when an expression refers to a name that is not bound."""

    def __init__(self, name: str) -> None:
        super().__init__(f"undefined variable: {name}")
        self.name = name


class ScopeError(TemplateError):
    """Raised for invalid scope stack operations."""
