"""Split template source into text, output and statement tokens."""

from __future__ import annotations

from dataclasses import dataclass

from .errors import TemplateSyntaxError


@dataclass(frozen=True)
class Token:
    """A piece of template source with its starting line."""

    kind: str
    value: str
    line: int


def tokenize(source: str) -> list[Token]:
    """Turn ``source`` into a flat list of tokens."""
    tokens: list[Token] = []
    position = 0
    line = 1
    length = len(source)

    while position < length:
        start = source.find("{", position)
        if start < 0:
            _append_text(tokens, source[position:], line)
            break

        opening = source[start:start + 2]
        if opening not in ("{{", "{%"):
            text = source[position:start + 1]
            _append_text(tokens, text, line)
            line += text.count("\n")
            position = start + 1
            continue

        if start > position:
            text = source[position:start]
            _append_text(tokens, text, line)
            line += text.count("\n")

        closing = "}}" if opening == "{{" else "%}"
        end = source.find(closing, start + 2)
        if end < 0:
            raise TemplateSyntaxError(f"unclosed tag on line {line}")

        kind = "expr" if opening == "{{" else "statement"
        tokens.append(Token(kind, source[start + 2:end].strip(), line))
        tag = source[start:end + 2]
        line += tag.count("\n")
        position = end + 2

    return tokens


def _append_text(tokens: list[Token], text: str, line: int) -> None:
    if text:
        tokens.append(Token("text", text, line))
