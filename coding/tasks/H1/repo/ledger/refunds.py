"""Turn a refund request into per-line refund amounts."""

from __future__ import annotations

from decimal import Decimal

from .allocation import allocate_units
from .currency import to_minor
from .models import Order, Refund, RefundLine


class RefundError(Exception):
    """Raised when a refund cannot be applied to an order."""


def plan_refund(
    order: Order,
    refunded_minor: int,
    amount: Decimal,
    refund_id: str,
) -> Refund:
    """Build a refund for ``amount`` and spread it over the order lines.

    ``amount`` is expressed in the order currency's major unit. The amount
    is converted to whole minor units before it is split, so every line is
    refunded in a value the payment processor can transfer.
    """
    requested = to_minor(amount, order.currency)
    if requested <= 0:
        raise RefundError("refund amount must be positive")
    if refunded_minor < 0:
        raise RefundError("refunded total cannot be negative")

    balance = order.total_minor - refunded_minor
    if requested > balance:
        raise RefundError(
            f"refund of {requested} minor units exceeds balance of {balance}"
        )

    weights = [line.weight_minor(order.currency) for line in order.lines]
    shares = allocate_units(requested, weights)
    lines = tuple(
        RefundLine(sku=line.sku, units=units)
        for line, units in zip(order.lines, shares)
    )
    return Refund(refund_id=refund_id, requested_minor=requested, lines=lines)
