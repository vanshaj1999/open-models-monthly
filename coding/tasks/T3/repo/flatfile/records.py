"""Lead records and the column set used by the CSV export."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

COLUMNS = ("name", "email", "notes", "tags")


@dataclass(frozen=True)
class Lead:
    """A person who asked to be contacted."""

    name: str
    email: str
    notes: str = ""
    tags: str = ""

    def as_dict(self) -> dict[str, str]:
        """The record as a plain mapping keyed by column name."""
        return {
            "name": self.name,
            "email": self.email,
            "notes": self.notes,
            "tags": self.tags,
        }


def infer_columns(rows: Iterable[Mapping[str, object]]) -> list[str]:
    """Column names collected from the rows, in first-seen order."""
    seen: list[str] = []
    for row in rows:
        for key in row:
            if key not in seen:
                seen.append(key)
    return seen


def to_dicts(leads: Iterable[Lead]) -> list[dict[str, str]]:
    """Convert lead objects into export rows."""
    return [lead.as_dict() for lead in leads]
