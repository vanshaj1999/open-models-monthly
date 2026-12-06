"""A CSV importer with header aliases, typed columns and duplicate checks."""

from .aliases import ALIASES, aliases_for, canonical_header, normalize_header
from .coercion import (
    coerce,
    parse_bool,
    parse_decimal,
    parse_int,
    parse_timestamp,
)
from .duplicates import Duplicate, find_duplicates, require_unique, row_key
from .errors import CoercionError, DuplicateError, HeaderError, ImportFailure
from .pipeline import ImportResult, RowIssue, convert_row, import_csv
from .reader import RawRow, read_rows
from .schema import Column, Schema

__all__ = [
    "ALIASES",
    "CoercionError",
    "Column",
    "Duplicate",
    "DuplicateError",
    "HeaderError",
    "ImportFailure",
    "ImportResult",
    "RawRow",
    "RowIssue",
    "Schema",
    "aliases_for",
    "canonical_header",
    "coerce",
    "convert_row",
    "find_duplicates",
    "import_csv",
    "normalize_header",
    "parse_bool",
    "parse_decimal",
    "parse_int",
    "parse_timestamp",
    "read_rows",
    "require_unique",
    "row_key",
]
