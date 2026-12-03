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
        t = st.peek()
        kw = st.kw(t)
        if kw is None and t.kind == "op" and t.value == "(":
            kw = "("
        parser = self.by_keyword.get(kw) if kw else None
        if parser is None:
            if self._starts_simple(t):
                return self.simple.parse()
            raise st.err(t.start, self._unexpected(t))
        node = parser.parse(kw)
        self.redirects.trailing(node)
        return st.finish(node)

    @staticmethod
    def _starts_simple(t) -> bool:
        return t.kind == "op" and t.value in REDIR_OPS or t.kind == "word"

    @staticmethod
    def _unexpected(t) -> str:
        return (
            f"unexpected {t.value!r}"
            if t.kind != "eof"
            else "unexpected end of file"
        )
