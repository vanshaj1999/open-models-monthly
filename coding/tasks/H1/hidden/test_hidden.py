from decimal import Decimal
from fractions import Fraction

import pytest

from ledger import (
    Ledger,
    LineItem,
    Order,
    RefundError,
    allocate_units,
)


def make_order(currency: str, prices: list[str]) -> Order:
    return Order(
        "O-1",
        currency,
        tuple(
            LineItem(f"line-{index}", 1, Decimal(price))
            for index, price in enumerate(prices)
        ),
    )


def test_allocation_conserves_total_when_shares_round_up():
    shares = allocate_units(1001, [3333, 3333, 3334])
    assert sum(shares) == 1001
    for share, weight in zip(shares, [3333, 3333, 3334]):
        exact = Fraction(1001 * weight, 10000)
        assert share in (exact.numerator // exact.denominator, -(-exact.numerator // exact.denominator))


def test_allocation_conserves_total_when_shares_round_down():
    shares = allocate_units(1000, [1, 1, 1])
    assert sum(shares) == 1000
    assert all(share in (333, 334) for share in shares)


def test_allocation_never_assigns_more_than_the_request():
    shares = allocate_units(2, [5, 5, 5, 5])
    assert sum(shares) == 2
    assert all(share >= 0 for share in shares)
    assert all(share in (0, 1) for share in shares)


def test_bhd_partial_refund_leaves_the_exact_remainder():
    ledger = Ledger([make_order("BHD", ["33.333", "33.333", "33.334"])])
    first = ledger.refund("O-1", Decimal("10.001"))
    assert first.allocated_minor == 10001
    assert ledger.refundable("O-1") == Decimal("89.999")

    second = ledger.refund("O-1", Decimal("89.999"))
    assert second.allocated_minor == 89999
    assert ledger.refundable_minor("O-1") == 0
    with pytest.raises(RefundError):
        ledger.refund("O-1", Decimal("0.001"))


def test_jpy_refund_parts_add_up_to_the_order_total():
    ledger = Ledger([make_order("JPY", ["333", "333", "334"])])
    first = ledger.refund("O-1", Decimal("100"))
    assert first.allocated_minor == 100
    second = ledger.refund("O-1", Decimal("900"))
    assert second.allocated_minor == 900
    assert ledger.refundable_minor("O-1") == 0
    assert sum(ledger.line_refunds("O-1").values()) == 1000


def test_usd_partial_refund_then_remainder_then_rejection():
    ledger = Ledger([make_order("USD", ["33.33", "33.33", "33.34"])])
    ledger.refund("O-1", Decimal("10.01"))
    assert ledger.refundable("O-1") == Decimal("89.99")
    ledger.refund("O-1", Decimal("89.99"))
    assert ledger.refundable_minor("O-1") == 0
    with pytest.raises(RefundError):
        ledger.refund("O-1", Decimal("0.01"))


def test_line_refunds_match_the_amount_that_was_requested():
    ledger = Ledger([make_order("BHD", ["10.000", "20.000", "70.000"])])
    refund = ledger.refund("O-1", Decimal("12.345"))
    assert refund.requested_minor == 12345
    assert refund.allocated_minor == 12345
    assert sum(line.units for line in refund.lines) == 12345
    assert sum(ledger.line_refunds("O-1").values()) == 12345
