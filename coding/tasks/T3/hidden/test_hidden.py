import csv
import io

from flatfile import COLUMNS, render


def parse(text: str) -> tuple[list[str], list[dict[str, str]]]:
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    header = rows[0]
    return header, [dict(zip(header, row)) for row in rows[1:]]


def test_commas_stay_inside_one_cell():
    header, rows = parse(render([{"name": "Smith, John", "email": "js@example.com"}]))
    assert header == ["name", "email"]
    assert rows == [{"name": "Smith, John", "email": "js@example.com"}]


def test_double_quotes_round_trip():
    text = render([{"name": 'Ada "The Countess" Lovelace', "notes": ""}])
    _, rows = parse(text)
    assert rows == [{"name": 'Ada "The Countess" Lovelace', "notes": ""}]


def test_newlines_stay_inside_one_cell():
    notes = "called twice\nasked for a quote"
    text = render([{"name": "Ada", "notes": notes}])
    _, rows = parse(text)
    assert len(rows) == 1
    assert rows[0]["notes"] == notes


def test_mixed_values_keep_rows_aligned():
    leads = [
        {"name": "Smith, John", "notes": 'said "maybe"\nnext week'},
        {"name": "Plain", "notes": ""},
        {"name": 'Quote "only"', "notes": "line one\r\nline two"},
    ]
    text = render(leads, COLUMNS)
    _, rows = parse(text)
    assert len(rows) == 3
    assert rows[0]["name"] == "Smith, John"
    assert rows[0]["notes"] == 'said "maybe"\nnext week'
    assert rows[1]["name"] == "Plain"
    assert rows[2]["name"] == 'Quote "only"'
    assert rows[2]["notes"] == "line one\r\nline two"
