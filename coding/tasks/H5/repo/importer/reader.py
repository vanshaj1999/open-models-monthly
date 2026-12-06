"""Read CSV text and apply the canonical header names."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass

from .aliases import canonical_header
from .errors import HeaderError
from .schema import Schema


@dataclass(frozen=True)
class RawRow:
    """A CSV row keyed by canonical column name."""

    line: int
    values: dict[str, str]


def read_rows(text: str, schema: Schema | None = None) -> list[RawRow]:
    """Read ``text`` as CSV and return rows keyed by canonical header."""
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        return []

    canonical = [canonical_header(cell) for cell in header]
    if any(not name for name in canonical):
        raise HeaderError("every column needs a header")
    if len(set(canonical)) != len(canonical):
        raise HeaderError("headers map to duplicate column names")

    if schema is not None:
        missing = [
            column.name
            for column in schema.columns
            if column.required and column.name not in canonical
        ]
        if missing:
            raise HeaderError(f"missing required columns: {', '.join(missing)}")

    rows: list[RawRow] = []
    for line, cells in enumerate(reader, start=2):
        if not any(cell.strip() for cell in cells):
            continue
        if len(cells) > len(canonical):
            raise HeaderError(f"line {line} has more cells than the header")
        values = {
            name: cells[index] if index < len(cells) else ""
            for index, name in enumerate(canonical)
        }
        rows.append(RawRow(line=line, values=values))
    return rows
