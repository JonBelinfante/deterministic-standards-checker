# python-kind: library
"""One command: chosen by its first token.

One job: look at the first token and hand the command to the parser
registered for it. A new kind of command is a new parser registered
here; this module does not change.
"""
from __future__ import annotations

from typing import Optional, Protocol

from bashcheck.outline.nodes import Node
from bashcheck.outline.redirects import RedirectParser
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import REDIR_OPS


class CommandParser(Protocol):
    """Parses one kind of command. `keywords` are the reserved words it starts with, or `("(",)` for a parenthesis."""

    keywords: tuple

    def parse(self, keyword: str) -> Node:
        """Parse the command that starts at the next token."""


class SimpleParser(Protocol):
    def parse(self) -> Node:
        """Parse a command that starts with no keyword."""


class Commands:
    def __init__(self, stream: Stream, redirects: RedirectParser) -> None:
        self.st = stream
        self.redirects = redirects
        self.by_keyword: dict[str, CommandParser] = {}
        self.simple: Optional[SimpleParser] = None

    def register(self, parser: CommandParser) -> None:
        for keyword in parser.keywords:
            self.by_keyword[keyword] = parser

    def use_simple(self, parser: SimpleParser) -> None:
        """The parser for a command that starts with no keyword."""
        self.simple = parser

    def parse_command(self) -> Node:
        """Parse one command: a compound command chosen by its keyword
        (`if`, `while`, `for`, `case`, `{`, `[[`, `function`, `(`) or a
        simple command. Redirections after a compound command belong to
        it.
        """
        st = self.st
        token = st.peek()
        kw = st.kw(token)
        if kw is None and token.kind == "op" and token.value == "(":
            kw = "("
        parser = self.by_keyword.get(kw) if kw else None
        if parser is None:
            if self._starts_simple(token):
                return self.simple.parse()
            raise st.err(token.start, self._unexpected(token))
        node = parser.parse(kw)
        self.redirects.trailing(node)
        return st.finish(node)

    @staticmethod
    def _starts_simple(token) -> bool:
        return (
            token.kind == "op"
            and token.value in REDIR_OPS
            or token.kind == "word"
        )

    @staticmethod
    def _unexpected(token) -> str:
        return (
            f"unexpected {token.value!r}"
            if token.kind != "eof"
            else "unexpected end of file"
        )
