"""Column and schema definitions for imported CSV files."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

KINDS = ("str", "int", "decimal", "bool", "timestamp")


@dataclass(frozen=True)
class Column:
    """One expected column in the input file."""

    name: str
    kind: str = "str"
    required: bool = False
    default: Any = None

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("column name is required")
        if self.kind not in KINDS:
            raise ValueError(f"unknown column kind: {self.kind!r}")


@dataclass(frozen=True)
class Schema:
    """The columns to import and the fields that identify a row."""

    columns: tuple[Column, ...]
    key: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        names = [column.name for column in self.columns]
        if len(names) != len(set(names)):
            raise ValueError("column names must be unique")
        unknown = [name for name in self.key if name not in names]
        if unknown:
            raise ValueError(f"key fields are not columns: {unknown!r}")

    @property
    def names(self) -> tuple[str, ...]:
        """The column names in schema order."""
        return tuple(column.name for column in self.columns)

    def column(self, name: str) -> Column:
        """Look up a column by name."""
        for column in self.columns:
            if column.name == name:
                return column
        raise KeyError(name)
