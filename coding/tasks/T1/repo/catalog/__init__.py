"""Tiny client and pagination helpers for a read-only catalog API."""

from .client import CatalogClient
from .models import Page, Record
from .pagination import (
    collect,
    collect_ids,
    iter_ids,
    iter_records,
    page_at,
    page_count,
)

__all__ = [
    "CatalogClient",
    "Page",
    "Record",
    "collect",
    "collect_ids",
    "iter_ids",
    "iter_records",
    "page_at",
    "page_count",
]
