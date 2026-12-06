"""Import CSV text into typed rows."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .coercion import coerce
from .duplicates import Duplicate, find_duplicates
from .errors import CoercionError
from .reader import RawRow, read_rows
from .schema import Schema


@dataclass(frozen=True)
class RowIssue:
    """A row that could not be imported."""

    line: int
    column: str | None
    message: str
    value: str | None = None


@dataclass
class ImportResult:
    """The accepted rows, rejected rows and duplicate keys."""

    rows: list[dict[str, Any]] = field(default_factory=list)
    duplicates: list[Duplicate] = field(default_factory=list)
    errors: list[RowIssue] = field(default_factory=list)
    total_rows: int = 0

    @property
    def imported(self) -> int:
        return len(self.rows)

    @property
    def rejected(self) -> int:
        return len(self.errors) + len(self.duplicates)

    @property
    def ok(self) -> bool:
        return not self.errors and not self.duplicates


def convert_row(raw: RawRow, schema: Schema) -> dict[str, Any]:
    """Convert one raw row according to the schema columns."""
    converted: dict[str, Any] = {}
    for column in schema.columns:
        value = raw.values.get(column.name, "")
        if value.strip() == "":
            if column.required:
                raise CoercionError(
                    value,
                    "required value is empty",
                    column.name,
                )
            converted[column.name] = column.default
            continue
        converted[column.name] = coerce(value, column)
    return converted


def import_csv(text: str, schema: Schema) -> ImportResult:
    """Read, convert and de-duplicate CSV text."""
    raw_rows = read_rows(text, schema)
    result = ImportResult(total_rows=len(raw_rows))

    converted: list[dict[str, Any]] = []
    for raw in raw_rows:
        try:
            converted.append(convert_row(raw, schema))
        except CoercionError as exc:
            result.errors.append(
                RowIssue(
                    line=raw.line,
                    column=exc.column,
                    message=exc.message,
                    value=None if exc.value is None else str(exc.value),
                )
            )

    duplicates = find_duplicates(converted, schema.key)
    result.duplicates.extend(duplicates)
    dropped = {duplicate.second for duplicate in duplicates}
    result.rows = [
        row for index, row in enumerate(converted) if index not in dropped
    ]
    return result
