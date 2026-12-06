"""A small ledger that records orders and their refunds."""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal

from .currency import from_minor
from .models import Order, Refund
from .refunds import RefundError, plan_refund


class LedgerError(Exception):
    """Raised for ledger operations that cannot be completed."""


class Ledger:
    """Track orders and the refunds recorded against them."""

    def __init__(self, orders: Iterable[Order] = ()) -> None:
        self._orders: dict[str, Order] = {}
        self._refunds: dict[str, list[Refund]] = {}
        self._refund_ids: set[str] = set()
        for order in orders:
            self.add_order(order)

    def add_order(self, order: Order) -> None:
        """Register an order under its identifier."""
        if order.order_id in self._orders:
            raise LedgerError(f"order already exists: {order.order_id}")
        self._orders[order.order_id] = order
        self._refunds[order.order_id] = []

    @property
    def order_ids(self) -> tuple[str, ...]:
        """Every registered order, in insertion order."""
        return tuple(self._orders)

    def get_order(self, order_id: str) -> Order:
        """Return the stored order."""
        try:
            return self._orders[order_id]
        except KeyError:
            raise LedgerError(f"unknown order: {order_id}") from None

    def refunds(self, order_id: str) -> tuple[Refund, ...]:
        """All refunds recorded against an order, oldest first."""
        self.get_order(order_id)
        return tuple(self._refunds[order_id])

    def refunded_minor(self, order_id: str) -> int:
        """Total already refunded, in whole minor units."""
        self.get_order(order_id)
        return sum(refund.allocated_minor for refund in self._refunds[order_id])

    def refundable_minor(self, order_id: str) -> int:
        """The number of minor units that can still be refunded."""
        order = self.get_order(order_id)
        return order.total_minor - self.refunded_minor(order_id)

    def refundable(self, order_id: str) -> Decimal:
        """The refundable balance in the order currency's major unit."""
        order = self.get_order(order_id)
        return from_minor(self.refundable_minor(order_id), order.currency)

    def refund(
        self,
        order_id: str,
        amount: Decimal | int | str,
        refund_id: str | None = None,
    ) -> Refund:
        """Record a refund of ``amount`` against an order."""
        order = self.get_order(order_id)
        if refund_id is None:
            refund_id = f"{order_id}-{len(self._refunds[order_id]) + 1}"
        if refund_id in self._refund_ids:
            raise LedgerError(f"refund already exists: {refund_id}")

        try:
            requested = Decimal(str(amount))
        except Exception:
            raise RefundError(f"invalid refund amount: {amount!r}") from None

        refund = plan_refund(
            order,
            refunded_minor=self.refunded_minor(order_id),
            amount=requested,
            refund_id=refund_id,
        )
        self._refunds[order_id].append(refund)
        self._refund_ids.add(refund_id)
        return refund

    def line_refunds(self, order_id: str) -> dict[str, int]:
        """Refunded minor units per SKU across all refunds on an order."""
        self.get_order(order_id)
        totals: dict[str, int] = {}
        for refund in self._refunds[order_id]:
            for line in refund.lines:
                totals[line.sku] = totals.get(line.sku, 0) + line.units
        return totals
