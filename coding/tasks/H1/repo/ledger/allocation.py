"""Proportional allocation of whole minor units."""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal, ROUND_HALF_UP


def allocate_units(amount: int, weights: Sequence[int]) -> list[int]:
    """Split ``amount`` across ``weights`` in proportion to their size.

    The result holds one whole minor-unit count per weight and is intended
    to sum to ``amount`` even when the individual shares do not divide
    evenly.
    """
    if amount < 0:
        raise ValueError("amount cannot be negative")
    if not weights:
        raise ValueError("at least one weight is required")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights cannot be negative")

    total_weight = sum(weights)
    if total_weight == 0:
        return _even_split(amount, len(weights))

    shares: list[int] = []
    for weight in weights:
        exact = Decimal(amount) * Decimal(weight) / Decimal(total_weight)
        shares.append(int(exact.quantize(Decimal("1"), rounding=ROUND_HALF_UP)))
    return shares


def _even_split(amount: int, count: int) -> list[int]:
    """Spread an amount over equal, possibly empty, weights."""
    base, remainder = divmod(amount, count)
    return [base + (1 if index < remainder else 0) for index in range(count)]
