from dataclasses import replace
from decimal import Decimal

import pytest

from importer import (
    CoercionError,
    Column,
    HeaderError,
    Schema,
    import_csv,
    parse_int,
    read_rows,
)


SCHEMA = Schema(
    columns=(
        Column("order_id", required=True),
        Column("email"),
        Column("amount", "decimal"),
        Column("created_at", "timestamp"),
        Column("active", "bool", default=False),
        Column("note"),
    ),
)


def test_headers_are_mapped_and_values_are_coerced():
    text = (
        "Order ID,E-Mail,Total,Created At,Enabled,Note\n"
        'A-1,ada@example.com,"$1,234.50",2024-03-01T12:00:00+00:00,yes,vip\n'
        "A-2,grace@example.com,99.00,2024-03-02T09:15:00+00:00,no,\n"
    )
    result = import_csv(text, SCHEMA)

    assert result.imported == 2
    first = result.rows[0]
    assert first["order_id"] == "A-1"
    assert first["email"] == "ada@example.com"
    assert first["amount"] == Decimal("1234.50")
    assert first["created_at"].year == 2024
    assert first["created_at"].hour == 12
    assert first["active"] is True
    assert first["note"] == "vip"


def test_missing_optional_values_use_defaults():
    text = "order_id,email,amount,created_at,active,note\nA-1,a@x.test,5.00,2024-01-01T00:00:00Z,,\n"
    result = import_csv(text, SCHEMA)
    row = result.rows[0]
    assert row["active"] is False
    assert row["note"] is None


def test_identical_keys_are_detected():
    schema = replace(SCHEMA, key=("created_at",))
    text = (
        "order_id,email,amount,created_at,active\n"
        "A-1,a@x.test,5.00,2024-01-01T00:00:00+00:00,true\n"
        "A-2,b@x.test,5.00,2024-01-01T00:00:00+00:00,true\n"
    )
    result = import_csv(text, schema)
    assert result.imported == 1
    assert len(result.duplicates) == 1


def test_different_keys_are_kept():
    schema = replace(SCHEMA, key=("created_at",))
    text = (
        "order_id,email,amount,created_at,active\n"
        "A-1,a@x.test,5.00,2024-01-01T00:00:00+00:00,true\n"
        "A-2,b@x.test,5.00,2024-01-01T01:00:00+00:00,true\n"
    )
    result = import_csv(text, schema)
    assert result.imported == 2
    assert result.duplicates == []


def test_missing_required_header_is_an_error():
    text = "email,amount\nada@example.com,5.00\n"
    with pytest.raises(HeaderError):
        read_rows(text, SCHEMA)


def test_bad_cell_is_reported_against_its_column():
    text = "order_id,email,amount,created_at\nA-1,a@x.test,not-money,2024-01-01T00:00:00Z\n"
    result = import_csv(text, SCHEMA)
    assert result.imported == 0
    assert len(result.errors) == 1
    assert result.errors[0].column == "amount"


def test_integer_and_alias_helpers():
    assert parse_int(" 1,250 ") == 1250
    rows = read_rows("Ref,Ordered At\nA-9,2024-01-01T00:00:00Z\n")
    assert rows[0].values["order_id"] == "A-9"
    assert rows[0].values["created_at"] == "2024-01-01T00:00:00Z"
