"""Order and refund value objects."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .currency import quantize, to_minor


@dataclass(frozen=True)
class LineItem:
    """One product line on an order."""

    sku: str
    quantity: int
    unit_price: Decimal

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if not isinstance(self.unit_price, Decimal):
            object.__setattr__(self, "unit_price", Decimal(str(self.unit_price)))
        if self.unit_price < 0:
            raise ValueError("unit price cannot be negative")

    @property
    def amount(self) -> Decimal:
        """The line amount before currency rounding."""
        return self.unit_price * self.quantity

    def weight_minor(self, code: str) -> int:
        """The line amount as whole minor units of ``code``."""
        return to_minor(self.amount, code)


@dataclass(frozen=True)
class RefundLine:
    """The part of a refund that belongs to one order line."""

    sku: str
    units: int


@dataclass(frozen=True)
class Refund:
    """A refund request together with its per-line split."""

    refund_id: str
    requested_minor: int
    lines: tuple[RefundLine, ...]

    @property
    def allocated_minor(self) -> int:
        """The total actually assigned to the order lines."""
        return sum(line.units for line in self.lines)


@dataclass(frozen=True)
class Order:
    """A collection of line items paid in a single currency."""

    order_id: str
    currency: str
    lines: tuple[LineItem, ...]

    def __post_init__(self) -> None:
        if not self.order_id:
            raise ValueError("order id is required")
        if not self.lines:
            raise ValueError("an order needs at least one line")
        object.__setattr__(self, "currency", self.currency.strip().upper())
        object.__setattr__(self, "lines", tuple(self.lines))

    @property
    def total(self) -> Decimal:
        """The order total in major units, rounded per line."""
        total = Decimal("0")
        for line in self.lines:
            total += quantize(line.amount, self.currency)
        return total

    @property
    def total_minor(self) -> int:
        """The order total in whole minor units."""
        return sum(line.weight_minor(self.currency) for line in self.lines)

    def skus(self) -> tuple[str, ...]:
        """The SKUs on the order, in line order."""
        return tuple(line.sku for line in self.lines)
