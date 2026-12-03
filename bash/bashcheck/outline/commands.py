# python-kind: library
"""One command: chosen by its first token.

One job: look at the first token and hand the command to the parser
registered for it. A new kind of command is a new parser registered
here; this module does not change.
"""
from __future__ import annotations

__all__ = ["CommandParser", "Commands", "SimpleParser"]

from typing import Protocol

from bashcheck.outline.nodes import Node
from bashcheck.outline.redirects import RedirectParser
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import REDIR_OPS, Tok


class CommandParser(Protocol):
    """Parses one kind of command.

    `keywords` are the reserved words it starts with, or `("(",)` for a
    parenthesis.
    """

    keywords: tuple[str, ...]

    def parse(self, keyword: str) -> Node:
        """Parse the command that starts at the next token.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the command.
        """


class SimpleParser(Protocol):
    """Parses a command that starts with no keyword."""

    def parse(self) -> Node:
        """Parse a command that starts with no keyword."""


class Commands:
    """Chooses the parser of one command by its first token.

    Attributes:
        st: The token stream.
        redirects: Reads redirections.
        by_keyword: The parser registered for each keyword.
        simple: The parser of a command with no keyword.
    """

    def __init__(self, stream: Stream, redirects: RedirectParser) -> None:
        self.st = stream
        self.redirects = redirects
        self.by_keyword: dict[str, CommandParser] = {}
        self.simple: SimpleParser | None = None

    def register(self, parser: CommandParser) -> None:
        """Use a parser for the keywords it names.

        Args:
            parser: The parser to register.
        """
        for keyword in parser.keywords:
            self.by_keyword[keyword] = parser

    def use_simple(self, parser: SimpleParser) -> None:
        """Set the parser for a command that starts with no keyword.

        Args:
            parser: The parser of a simple command.
        """
        self.simple = parser

    def parse_command(self) -> Node:
        """Parse one command.

        It is a compound command chosen by its keyword (`if`, `while`,
        `for`, `case`, `{`, `[[`, `function`, `(`) or a simple command.
        Redirections after a compound command belong to it.

        Returns:
            The node of the command.
        """
        st = self.st
        token = st.peek()
        kw = st.kw(token)
        if kw is None and token.kind == "op" and token.value == "(":
            kw = "("
        parser = self.by_keyword.get(kw) if kw else None
        if parser is None:
            if _starts_simple(token):
                return self.simple.parse()
            raise st.err(token.start, _unexpected(token))
        node = parser.parse(kw)
        self.redirects.trailing(node)
        return st.finish(node)


def _starts_simple(token: Tok) -> bool:
    return (
        token.kind == "op" and token.value in REDIR_OPS or token.kind == "word"
    )


def _unexpected(token: Tok) -> str:
    return (
        f"unexpected {token.value!r}"
        if token.kind != "eof"
        else "unexpected end of file"
    )
