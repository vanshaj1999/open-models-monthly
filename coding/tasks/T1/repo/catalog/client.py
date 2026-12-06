"""An in-memory stand-in for the hosted catalog API.

The real service numbers pages from one and reports the size of the whole
collection on every response. Requests that overshoot the end of a
collection are clamped to the final page, so a caller which asks for one
page too many still receives data instead of an error.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

from .models import Page, Record


class CatalogClient:
    """Read pages of records from a catalog collection."""

    def __init__(
        self,
        records: Iterable[Record],
        default_page_size: int = 20,
    ) -> None:
        if default_page_size < 1:
            raise ValueError("page size must be positive")
        self._records: tuple[Record, ...] = tuple(records)
        self.default_page_size = default_page_size

    def count(self) -> int:
        """Total number of records in the collection."""
        return len(self._records)

    def page_size(self, per_page: int | None = None) -> int:
        """Resolve the page size for a call, falling back to the default."""
        size = self.default_page_size if per_page is None else per_page
        if size < 1:
            raise ValueError("page size must be positive")
        return size

    def last_page(self, per_page: int | None = None) -> int:
        """Number of the final page for the requested page size."""
        size = self.page_size(per_page)
        if not self._records:
            return 1
        return math.ceil(len(self._records) / size)

    def fetch(self, number: int, per_page: int | None = None) -> Page:
        """Return one page of records.

        ``number`` is one based. Values below one are rejected; values past
        the final page are clamped to the final page.
        """
        size = self.page_size(per_page)
        if number < 1:
            raise ValueError("page numbers start at 1")
        number = min(number, self.last_page(size))
        start = (number - 1) * size
        chunk = self._records[start:start + size]
        return Page(
            items=chunk,
            number=number,
            per_page=size,
            total=len(self._records),
        )

    def records(self) -> Sequence[Record]:
        """A snapshot of every record in catalog order."""
        return self._records

    def __len__(self) -> int:
        return len(self._records)

    def __iter__(self):
        return iter(self._records)
