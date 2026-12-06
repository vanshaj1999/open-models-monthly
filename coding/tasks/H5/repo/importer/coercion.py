"""Convert CSV text into Python values."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from .errors import CoercionError
from .schema import Column

TRUE_WORDS = {"true", "yes", "y", "1", "on"}
FALSE_WORDS = {"false", "no", "n", "0", "off"}
CURRENCY_SYMBOLS = ("$", "\u20ac", "\u00a3", "\u00a5", "\u20b9")


def parse_bool(value: str) -> bool:
    """Parse the usual textual spellings of a boolean."""
    text = value.strip().lower()
    if text in TRUE_WORDS:
        return True
    if text in FALSE_WORDS:
        return False
    raise CoercionError(value, "not a boolean")


def parse_int(value: str) -> int:
    """Parse an integer, allowing thousands separators."""
    text = value.strip().replace(",", "").replace("_", "")
    try:
        return int(text)
    except ValueError:
        pass
    try:
        number = Decimal(text)
    except InvalidOperation:
        raise CoercionError(value, "not an integer") from None
    if number != number.to_integral_value():
        raise CoercionError(value, "not an integer")
    return int(number)


def parse_decimal(value: str) -> Decimal:
    """Parse a monetary amount, allowing symbols and separators."""
    text = value.strip().replace(",", "").replace(" ", "")
    for symbol in CURRENCY_SYMBOLS:
        text = text.replace(symbol, "")
    try:
        return Decimal(text)
    except InvalidOperation:
        raise CoercionError(value, "not a decimal number") from None


def parse_timestamp(value: str) -> datetime:
    """Parse an ISO 8601 timestamp."""
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        raise CoercionError(value, "not a timestamp") from None
    return parsed.replace(tzinfo=None)


def coerce(value: str, column: Column) -> object:
    """Convert one raw cell to the type declared by ``column``."""
    text = value.strip()
    if text == "":
        return column.default

    try:
        if column.kind == "str":
            return text
        if column.kind == "int":
            return parse_int(text)
        if column.kind == "decimal":
            return parse_decimal(text)
        if column.kind == "bool":
            return parse_bool(text)
        return parse_timestamp(text)
    except CoercionError as exc:
        raise CoercionError(exc.value, exc.message, column.name) from None
