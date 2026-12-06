"""Data types shared by the catalog client and the paginator."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    """A single item returned by the catalog service."""

    id: int
    name: str
    category: str = "general"


@dataclass(frozen=True)
class Page:
    """One page of records together with the paging metadata."""

    items: tuple[Record, ...]
    number: int
    per_page: int
    total: int

    @property
    def is_empty(self) -> bool:
        return not self.items

    @property
    def start_index(self) -> int:
        return (self.number - 1) * self.per_page

    @property
    def stop_index(self) -> int:
        return self.start_index + len(self.items)
