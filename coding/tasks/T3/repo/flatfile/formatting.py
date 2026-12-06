"""Turn record values into cells for the CSV export."""

from __future__ import annotations

from collections.abc import Mapping, Sequence


def cell(value: object) -> str:
    """Render a single value as a text cell."""
    if value is None:
        return ""
    text = str(value)
    if '"' in text:
        text = text.replace('"', '\\"')
    return text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")


def row_cells(row: Mapping[str, object], columns: Sequence[str]) -> list[str]:
    """Render one row in the order given by ``columns``."""
    return [cell(row.get(column, "")) for column in columns]


def header_cells(columns: Sequence[str]) -> list[str]:
    """Render the header row."""
    return [cell(column) for column in columns]
