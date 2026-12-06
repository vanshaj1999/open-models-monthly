"""Helpers that walk a catalog collection page by page."""

from __future__ import annotations

from collections.abc import Iterator

from .client import CatalogClient
from .models import Page, Record


def page_count(total: int, per_page: int) -> int:
    """Return how many pages are needed to serve ``total`` records."""
    if per_page < 1:
        raise ValueError("page size must be positive")
    if total <= 0:
        return 0
    full_pages = total // per_page
    return full_pages + 1


def page_at(
    client: CatalogClient,
    number: int,
    per_page: int | None = None,
) -> Page:
    """Fetch a single page from ``client``."""
    return client.fetch(number, per_page)


def iter_records(
    client: CatalogClient,
    per_page: int | None = None,
) -> Iterator[Record]:
    """Yield every record held by ``client`` in catalog order."""
    size = client.page_size(per_page)
    for number in range(1, page_count(client.count(), size) + 1):
        yield from client.fetch(number, size).items


def collect(
    client: CatalogClient,
    per_page: int | None = None,
) -> list[Record]:
    """Return every record held by ``client`` as a list."""
    return list(iter_records(client, per_page))


def iter_ids(
    client: CatalogClient,
    per_page: int | None = None,
) -> Iterator[int]:
    """Yield the identifier of every record."""
    for record in iter_records(client, per_page):
        yield record.id


def collect_ids(
    client: CatalogClient,
    per_page: int | None = None,
) -> list[int]:
    """Return the identifier of every record as a list."""
    return [record.id for record in iter_records(client, per_page)]
