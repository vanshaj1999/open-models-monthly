"""Write lead rows as a comma separated file.

The writer assembles each line itself so the output stays the same on every
platform and is easy to diff in review.
"""

from __future__ import annotations

import io
from collections.abc import Iterable, Mapping, Sequence

from .formatting import header_cells, row_cells
from .records import COLUMNS, Lead, infer_columns, to_dicts


def build_line(cells: Iterable[object]) -> str:
    """Join rendered cells into one output line."""
    return ",".join(str(value) for value in cells) + "\n"


def write_export(
    rows: Iterable[Mapping[str, object]],
    out: io.TextIOBase,
    columns: Sequence[str] | None = None,
) -> None:
    """Write ``rows`` to ``out`` with a header line first."""
    materialised = list(rows)
    names = list(columns) if columns is not None else infer_columns(materialised)
    out.write(build_line(header_cells(names)))
    for row in materialised:
        out.write(build_line(row_cells(row, names)))


def render(
    rows: Iterable[Mapping[str, object]],
    columns: Sequence[str] | None = None,
) -> str:
    """Return the export as a string."""
    buffer = io.StringIO()
    write_export(rows, buffer, columns)
    return buffer.getvalue()


def write_leads(leads: Iterable[Lead], out: io.TextIOBase) -> None:
    """Write lead objects to ``out`` using the standard column set."""
    write_export(to_dicts(leads), out, COLUMNS)


def render_leads(leads: Iterable[Lead]) -> str:
    """Return the export of lead objects as a string."""
    return render(to_dicts(leads), COLUMNS)
