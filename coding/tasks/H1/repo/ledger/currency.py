"""Currency metadata and minor-unit conversion helpers."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class Currency:
    """A currency and the number of decimal places it uses."""

    code: str
    exponent: int
    symbol: str = ""

    @property
    def unit(self) -> Decimal:
        """The value of one minor unit in the major unit."""
        return Decimal(1).scaleb(-self.exponent)


CURRENCIES: dict[str, Currency] = {
    "USD": Currency("USD", 2, "$"),
    "EUR": Currency("EUR", 2, "\u20ac"),
    "GBP": Currency("GBP", 2, "\u00a3"),
    "CHF": Currency("CHF", 2, "CHF "),
    "JPY": Currency("JPY", 0, "\u00a5"),
    "KRW": Currency("KRW", 0, "\u20a9"),
    "BHD": Currency("BHD", 3, "BD "),
    "KWD": Currency("KWD", 3, "KD "),
}


def get_currency(code: str) -> Currency:
    """Look up a currency by its three letter code."""
    key = code.strip().upper()
    try:
        return CURRENCIES[key]
    except KeyError:
        raise ValueError(f"unknown currency: {code!r}") from None


def unit_size(code: str) -> Decimal:
    """The decimal size of one minor unit, for example ``0.01``."""
    return get_currency(code).unit


def quantize(amount: Decimal, code: str) -> Decimal:
    """Round ``amount`` to the smallest unit used by ``code``."""
    return amount.quantize(unit_size(code), rounding=ROUND_HALF_UP)


def to_minor(amount: Decimal, code: str) -> int:
    """Convert a major-unit amount to a whole number of minor units."""
    currency = get_currency(code)
    return int(quantize(amount, code).scaleb(currency.exponent))


def from_minor(units: int, code: str) -> Decimal:
    """Convert whole minor units back to a major-unit amount."""
    currency = get_currency(code)
    return Decimal(units).scaleb(-currency.exponent)


def format_minor(units: int, code: str) -> str:
    """Render a minor-unit amount with the currency symbol."""
    currency = get_currency(code)
    value = from_minor(units, code)
    text = f"{value:,.{currency.exponent}f}"
    return f"{currency.symbol}{text}" if currency.symbol else text
