from decimal import Decimal

import pytest

from ledger import (
    Ledger,
    LineItem,
    Order,
    RefundError,
    from_minor,
    to_minor,
)


def usd_order(order_id: str = "A-1") -> Order:
    return Order(
        order_id,
        "USD",
        (
            LineItem("tea", 1, Decimal("30.00")),
            LineItem("mug", 1, Decimal("30.00")),
            LineItem("beans", 1, Decimal("30.00")),
        ),
    )


def test_order_total_follows_the_currency_precision():
    assert usd_order().total == Decimal("90.00")
    assert usd_order().total_minor == 9000
    assert to_minor(Decimal("1234.567"), "BHD") == 1234567
    assert to_minor(Decimal("1234.4"), "JPY") == 1234


def test_minor_units_convert_back_to_major_units():
    assert from_minor(1234, "BHD") == Decimal("1.234")
    assert from_minor(1234, "JPY") == Decimal("1234")


def test_full_refund_clears_the_balance():
    ledger = Ledger([usd_order()])
    refund = ledger.refund("A-1", Decimal("90.00"))
    assert refund.requested_minor == 9000
    assert refund.allocated_minor == 9000
    assert [line.units for line in refund.lines] == [3000, 3000, 3000]
    assert ledger.refundable("A-1") == Decimal("0.00")


def test_partial_refund_reduces_the_balance():
    ledger = Ledger([usd_order()])
    refund = ledger.refund("A-1", Decimal("30.00"))
    assert refund.allocated_minor == 3000
    assert ledger.refundable("A-1") == Decimal("60.00")
    assert ledger.refundable_minor("A-1") == 6000


def test_several_even_refunds_are_recorded_in_order():
    ledger = Ledger([usd_order()])
    ledger.refund("A-1", Decimal("30.00"), refund_id="r-1")
    ledger.refund("A-1", Decimal("15.00"), refund_id="r-2")
    assert [refund.refund_id for refund in ledger.refunds("A-1")] == ["r-1", "r-2"]
    assert ledger.refundable("A-1") == Decimal("45.00")
    assert ledger.line_refunds("A-1")["tea"] == 1500


def test_refund_above_the_balance_is_rejected():
    ledger = Ledger([usd_order()])
    with pytest.raises(RefundError):
        ledger.refund("A-1", Decimal("90.01"))
    assert ledger.refundable("A-1") == Decimal("90.00")
