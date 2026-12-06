"""Failures raised by the import pipeline."""

from __future__ import annotations


class ImportFailure(Exception):
    """Base class for import failures."""


class HeaderError(ImportFailure):
    """Raised when the header row cannot be mapped to the schema."""


class CoercionError(ImportFailure):
    """Raised when a cell cannot be converted to its column type."""

    def __init__(self, value: object, message: str, column: str | None = None) -> None:
        location = f" in column {column!r}" if column else ""
        super().__init__(f"{message}{location}: {value!r}")
        self.value = value
        self.message = message
        self.column = column


class DuplicateError(ImportFailure):
    """Raised when a caller requires unique keys and finds a duplicate."""
