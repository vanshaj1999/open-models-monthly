from dataclasses import replace
from datetime import datetime, timezone

from importer import Column, Schema, import_csv, parse_timestamp


BASE = Schema(
    columns=(
        Column("order_id"),
        Column("email"),
        Column("amount", "decimal"),
        Column("created_at", "timestamp"),
    ),
)


def import_rows(rows: list[str], key: tuple[str, ...]):
    text = "order_id,email,amount,created_at\n" + "\n".join(rows) + "\n"
    return import_csv(text, replace(BASE, key=key))


def test_same_instant_in_different_offsets_is_a_duplicate():
    result = import_rows(
        [
            "A-1,a@x.test,10.00,2024-03-01T12:00:00+00:00",
            "A-2,b@x.test,10.00,2024-03-01T13:00:00+01:00",
        ],
        ("created_at",),
    )
    assert result.imported == 1
    assert len(result.duplicates) == 1


def test_same_wall_clock_in_different_offsets_is_not_a_duplicate():
    result = import_rows(
        [
            "A-1,a@x.test,10.00,2024-03-01T12:00:00+00:00",
            "A-2,b@x.test,10.00,2024-03-01T12:00:00+01:00",
        ],
        ("created_at",),
    )
    assert result.imported == 2
    assert result.duplicates == []


def test_parsed_timestamp_keeps_the_moment():
    parsed = parse_timestamp("2024-05-01T09:30:00+02:00")
    assert parsed.tzinfo is not None
    assert parsed == datetime(2024, 5, 1, 7, 30, tzinfo=timezone.utc)


def test_z_suffix_matches_an_explicit_offset():
    result = import_rows(
        [
            "A-1,a@x.test,10.00,2024-05-01T07:30:00Z",
            "A-2,b@x.test,10.00,2024-05-01T09:30:00+02:00",
        ],
        ("created_at",),
    )
    assert result.imported == 1
    assert len(result.duplicates) == 1


def test_timestamp_without_an_offset_is_utc():
    result = import_rows(
        [
            "A-1,a@x.test,10.00,2024-01-01T12:00:00",
            "A-2,b@x.test,10.00,2024-01-01T13:00:00+01:00",
        ],
        ("created_at",),
    )
    assert result.imported == 1
    assert len(result.duplicates) == 1


def test_equal_decimals_are_a_duplicate_key():
    result = import_rows(
        [
            'A-1,a@x.test,"1,000.50",2024-01-01T00:00:00Z',
            "A-2,a@x.test,1000.5,2024-01-02T00:00:00Z",
        ],
        ("email", "amount"),
    )
    assert result.imported == 1
    assert len(result.duplicates) == 1


def test_fractional_seconds_compare_across_offsets():
    result = import_rows(
        [
            "A-1,a@x.test,10.00,2024-03-01T12:00:00.500+00:00",
            "A-2,b@x.test,10.00,2024-03-01T13:00:00.500+01:00",
        ],
        ("created_at",),
    )
    assert result.imported == 1
    assert len(result.duplicates) == 1
