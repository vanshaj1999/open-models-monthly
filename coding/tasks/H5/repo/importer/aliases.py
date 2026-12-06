"""Header aliases used by the CSV reader."""

from __future__ import annotations

import re

ALIASES: dict[str, tuple[str, ...]] = {
    "order_id": (
        "order_id",
        "order id",
        "orderid",
        "order",
        "reference",
        "ref",
        "id",
    ),
    "customer": (
        "customer",
        "customer_name",
        "customer name",
        "client",
        "name",
    ),
    "email": (
        "email",
        "e_mail",
        "e-mail",
        "email_address",
        "email address",
        "mail",
    ),
    "amount": (
        "amount",
        "total",
        "value",
        "price",
        "amount_usd",
    ),
    "created_at": (
        "created_at",
        "created at",
        "created",
        "timestamp",
        "date",
        "ordered_at",
        "ordered at",
    ),
    "active": (
        "active",
        "enabled",
        "is_active",
        "is active",
    ),
    "note": (
        "note",
        "notes",
        "comment",
        "memo",
    ),
}

_LOOKUP = {
    alias: canonical
    for canonical, aliases in ALIASES.items()
    for alias in aliases
}


def normalize_header(name: str) -> str:
    """Lowercase a header and reduce separators to single underscores."""
    text = name.strip().lower().replace("-", "_").replace(" ", "_")
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def canonical_header(name: str) -> str:
    """Map a header from a CSV file to the schema's column name."""
    key = normalize_header(name)
    return _LOOKUP.get(key, key)


def aliases_for(column: str) -> tuple[str, ...]:
    """The known header spellings for a canonical column."""
    return ALIASES.get(column, (column,))
