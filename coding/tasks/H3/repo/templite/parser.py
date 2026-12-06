"""Parse template tokens into a syntax tree."""

from __future__ import annotations

import re

from .errors import TemplateSyntaxError
from .lexer import Token, tokenize
from .nodes import ConditionalBranch, For, If, Node, Output, Text

_FOR = re.compile(r"for\s+([A-Za-z_]\w*)\s+in\s+(.+)")


class Parser:
    """Recursive descent parser for template blocks."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    def parse(self) -> tuple[Node, ...]:
        nodes, closing = self._block(())
        if closing is not None:
            raise TemplateSyntaxError(f"unexpected {closing!r}")
        return tuple(nodes)

    def _block(self, stops: tuple[str, ...]) -> tuple[list[Node], str | None]:
        nodes: list[Node] = []
        while self.position < len(self.tokens):
            token = self.tokens[self.position]
            if token.kind == "text":
                nodes.append(Text(token.value))
                self.position += 1
                continue
            if token.kind == "expr":
                nodes.append(Output(token.value))
                self.position += 1
                continue

            statement = token.value.strip()
            if not statement:
                raise TemplateSyntaxError(f"empty statement on line {token.line}")
            head = statement.split(None, 1)[0]
            if head in stops:
                return nodes, statement
            if head == "for":
                nodes.append(self._parse_for())
            elif head == "if":
                nodes.append(self._parse_if())
            elif head in ("elif", "else", "endif", "endfor"):
                raise TemplateSyntaxError(
                    f"unexpected {head!r} on line {token.line}"
                )
            else:
                raise TemplateSyntaxError(
                    f"unknown statement {head!r} on line {token.line}"
                )
        return nodes, None

    def _advance(self) -> Token:
        token = self.tokens[self.position]
        self.position += 1
        return token

    def _parse_for(self) -> For:
        token = self._advance()
        match = _FOR.fullmatch(token.value)
        if match is None:
            raise TemplateSyntaxError(f"invalid for statement on line {token.line}")
        name, iterable = match.group(1), match.group(2).strip()
        body, closing = self._block(("endfor",))
        if closing is None:
            raise TemplateSyntaxError(f"missing endfor for line {token.line}")
        if closing != "endfor":
            raise TemplateSyntaxError(f"unexpected {closing!r} on line {token.line}")
        self._advance()
        return For(name=name, iterable=iterable, body=tuple(body))

    def _parse_if(self) -> If:
        token = self._advance()
        condition = token.value[len("if"):].strip()
        if not condition:
            raise TemplateSyntaxError(f"missing condition on line {token.line}")

        branches: list[ConditionalBranch] = []
        body, closing = self._block(("elif", "else", "endif"))
        branches.append(ConditionalBranch(condition, tuple(body)))

        while closing is not None and closing.split(None, 1)[0] == "elif":
            branch_token = self._advance()
            branch_condition = branch_token.value[len("elif"):].strip()
            if not branch_condition:
                raise TemplateSyntaxError(
                    f"missing condition on line {branch_token.line}"
                )
            body, closing = self._block(("elif", "else", "endif"))
            branches.append(ConditionalBranch(branch_condition, tuple(body)))

        otherwise: tuple[Node, ...] = ()
        if closing is not None and closing.split(None, 1)[0] == "else":
            else_token = self._advance()
            if else_token.value.strip() != "else":
                raise TemplateSyntaxError(
                    f"unexpected {else_token.value!r} on line {else_token.line}"
                )
            body, closing = self._block(("endif",))
            otherwise = tuple(body)

        if closing is None:
            raise TemplateSyntaxError(f"missing endif for line {token.line}")
        if closing != "endif":
            raise TemplateSyntaxError(f"unexpected {closing!r} on line {token.line}")
        self._advance()
        return If(branches=tuple(branches), otherwise=otherwise)


def parse_tokens(tokens: list[Token]) -> tuple[Node, ...]:
    """Parse an existing token stream."""
    return Parser(tokens).parse()


def parse(source: str) -> tuple[Node, ...]:
    """Parse template source."""
    return parse_tokens(tokenize(source))
