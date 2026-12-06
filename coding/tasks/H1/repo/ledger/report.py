"""Read-only summaries of ledger activity."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .currency import format_minor, from_minor
from .ledger import Ledger


@dataclass(frozen=True)
class OrderSummary:
    """The money already moved and still available on one order."""

    order_id: str
    currency: str
    total_minor: int
    refunded_minor: int
    refundable_minor: int
    refund_count: int
    lines: tuple[tuple[str, int], ...]

    @property
    def total(self) -> Decimal:
        return from_minor(self.total_minor, self.currency)

    @property
    def refunded(self) -> Decimal:
        return from_minor(self.refunded_minor, self.currency)

    @property
    def refundable(self) -> Decimal:
        return from_minor(self.refundable_minor, self.currency)

    @property
    def settled(self) -> bool:
        """Whether there is nothing left to refund."""
        return self.refundable_minor == 0


def summarize(ledger: Ledger, order_id: str) -> OrderSummary:
    """Collect the totals and per-line refunds for an order."""
    order = ledger.get_order(order_id)
    refunds = ledger.refunds(order_id)
    line_totals = ledger.line_refunds(order_id)
    return OrderSummary(
        order_id=order.order_id,
        currency=order.currency,
        total_minor=order.total_minor,
        refunded_minor=ledger.refunded_minor(order_id),
        refundable_minor=ledger.refundable_minor(order_id),
        refund_count=len(refunds),
        lines=tuple(sorted(line_totals.items())),
    )


def render_statement(ledger: Ledger, order_id: str) -> str:
    """Render a short text statement for an order."""
    summary = summarize(ledger, order_id)
    lines = [
        f"Order {summary.order_id} ({summary.currency})",
        f"  total      {format_minor(summary.total_minor, summary.currency)}",
        f"  refunded   {format_minor(summary.refunded_minor, summary.currency)}",
        f"  refundable {format_minor(summary.refundable_minor, summary.currency)}",
        f"  refunds    {summary.refund_count}",
    ]
    if summary.lines:
        lines.append("  by line")
        for sku, units in summary.lines:
            lines.append(f"    {sku:<8} {format_minor(units, summary.currency)}")
    status = "settled" if summary.settled else "open"
    lines.append(f"  status     {status}")
    return "\n".join(lines) + "\n"


def totals_by_currency(ledger: Ledger) -> dict[str, tuple[Decimal, Decimal]]:
    """Sum order totals and refunds for each currency in the ledger."""
    totals: dict[str, tuple[Decimal, Decimal]] = {}
    for order_id in ledger.order_ids:
        order = ledger.get_order(order_id)
        total, refunded = totals.get(order.currency, (Decimal("0"), Decimal("0")))
        totals[order.currency] = (
            total + order.total,
            refunded + from_minor(ledger.refunded_minor(order_id), order.currency),
        )
    return totals
