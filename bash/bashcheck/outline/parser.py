# python-kind: library
"""The parser: text in, outline out.

Reads a whole Bash file and builds the outline described in nodes.py.
It never runs, sources or evaluates anything it reads. A file that is
not well formed raises ParseError with a line and column (PRS-001).

This module only joins the parts; each part has one job and lives in
its own module:

    cursor      the text, the read position, line and column
    words       quotes and the other parts of a word; it asks a
                Nesting for anything that needs the grammar
    dollar      the expansions that start with `$`
    groups      arrays, extended globs and process substitutions
    heredocs    here-document bodies
    lexer       tokens
    stream      the operations every grammar parser uses on the tokens
    statements  lists, and-or chains, pipelines
    commands    one command, chosen by its first token
    compound    if, while, for, case, group, subshell and arithmetic
    testexpr    `[[ ... ]]`
    simple      simple commands and function definitions
    redirects   redirections

`Parser` is also the `Nesting`: text inside `$(..)`, backticks,
`$((..))` and here-document bodies is read by a parser of its own over
the same file, so line and column stay true to the file.
"""
from __future__ import annotations

__all__ = ["Parser", "parse"]

from typing import Callable

from bashcheck.outline.arithmetic import ArithmeticReader
from bashcheck.outline.commands import Commands
from bashcheck.outline.compound import (
    CaseParser,
    ForParser,
    GroupParser,
    IfParser,
    ParenParser,
    WhileParser,
)
from bashcheck.outline.cursor import Cursor, Shifted
from bashcheck.outline.document import Outline, Source
from bashcheck.outline.heredocs import HeredocReader
from bashcheck.outline.lexer import Lexer
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import ParseError, Part
from bashcheck.outline.redirects import RedirectParser
from bashcheck.outline.simple import FunctionParser, SimpleParser
from bashcheck.outline.statements import Statements
from bashcheck.outline.stream import Stream
from bashcheck.outline.testexpr import DoubleBracketParser
from bashcheck.outline.words import WordReader


def parse(text: str, checkpoint: Callable[[], None] | None = None) -> Outline:
    """Parse a whole file.

    Args:
        text: The text of the file.
        checkpoint: Called between tokens; may raise to stop the parse.

    Returns:
        The outline of the file.

    Raises:
        ParseError: If the file is not well formed.
    """
    return Parser(text, checkpoint=checkpoint).parse_program()


class Parser:
    """Puts the readers together over one text.

    Attributes:
        checkpoint: Called between tokens; may raise to stop the parse.
        cursor: The cursor.
        words: The word reader.
        heredocs: The here-document reader.
        lexer: The lexer.
        commands: Chooses the parser of a command.
        statements: The parser of statement lists.
        stream: The token stream.
    """

    def __init__(
        self,
        text: str,
        outer: Source | Shifted | None = None,
        base: int = 0,
        *,
        semis: list[tuple[int, int]] | None = None,
        tokens: list[tuple[str, int, int, str]] | None = None,
        depth: int = 0,
        checkpoint: Callable[[], None] | None = None,
    ) -> None:
        self.checkpoint = checkpoint
        self.cursor = cursor = Cursor(
            text, outer, base, semis=semis, tokens=tokens, depth=depth
        )
        self.words = words = WordReader(cursor, self)
        self.heredocs = HeredocReader(cursor, self)
        self.lexer = lexer = Lexer(cursor, words, self.heredocs, checkpoint)
        stream = Stream(cursor, lexer)
        redirects = RedirectParser(stream, self.heredocs)
        arithmetic = ArithmeticReader(stream, self)
        self.commands = commands = Commands(stream, redirects)
        self.statements = statements = Statements(
            stream, commands.parse_command
        )
        functions = FunctionParser(stream, commands.parse_command)
        commands.use_simple(SimpleParser(stream, redirects, functions))
        for compound in (
            IfParser(stream, statements),
            WhileParser(stream, statements),
            ForParser(stream, statements, arithmetic),
            CaseParser(stream, statements),
            GroupParser(stream, statements),
            ParenParser(stream, statements, arithmetic),
            DoubleBracketParser(stream, words),
            functions,
        ):
            commands.register(compound)
        self.stream = stream

    # -- the whole text
    # ----------------------------------------------------------
    def parse_program(self) -> Outline:
        """Parse the whole text as a file.

        Returns:
            The outline.
        """
        st, cur = self.stream, self.cursor
        script = st.node("script", 0)
        script.body = self.statements.parse_list()
        unclosed = self.heredocs.first_unclosed()
        if unclosed is not None:
            raise ParseError(
                unclosed.line,
                unclosed.col,
                f"unclosed here-document `{unclosed.heredoc['delimiter']}`",
            )
        self.lexer.last_end = cur.n
        script.end_line = cur.pos(max(cur.n - 1, 0))[0]
        _link(script, None)
        return Outline(
            script,
            sorted(
                cur.comments, key=lambda comment: (comment.line, comment.col)
            ),
            cur.src,
            sorted(cur.semis),
            sorted(cur.tokens, key=lambda token: token[1]),
        )

    def parse_list_to_end(self) -> list[Node]:
        """Parse the whole text as a statement list.

        This is used for the inside of backticks.

        Returns:
            The statements.
        """
        body = self.statements.parse_list()
        for node in body:
            _link(node, None)
        return body

    # -- Nesting: text inside text
    # ---------------------------------------------------
    def substitution(self, start: int) -> list[Node]:
        """Parse the statements up to the matching `)`.

        The reading starts after `$(` or `<(`.

        Args:
            start: Where the substitution starts.

        Returns:
            The statements.
        """
        self.lexer.drop_lookahead()
        saved = self.heredocs.suspend()
        body = self.statements.parse_list(stop_ops=(")",))
        token = self.stream.peek()
        if not (token.kind == "op" and token.value == ")"):
            raise self.cursor.err(start, "unterminated command substitution")
        self.stream.take()
        self.heredocs.restore(saved)
        return body

    def backtick(self, text: str, base: int) -> list[Node]:
        """Parse the statements inside backticks.

        Args:
            text: The text.
            base: Where the text starts in the file.

        Returns:
            The statements.
        """
        return self._nested(text, base).parse_list_to_end()

    def fragment_parts(self, text: str, base: int) -> list[Part]:
        """Read the parts of a stretch of text.

        Args:
            text: The text.
            base: Where the text starts in the file.

        Returns:
            The parts.
        """
        return self._nested(text, base).words.read_parts("heredoc")

    def heredoc_parts(self, text: str, base: int) -> list[Part]:
        """Read the expansions in an unquoted body.

        The body adds no tokens or `;` of its own.

        Args:
            text: The text.
            base: Where the text starts in the file.

        Returns:
            The parts.
        """
        return Parser(
            text,
            self.cursor.src,
            base,
            depth=self.cursor.depth,
            checkpoint=self.checkpoint,
        ).words.read_parts("heredoc")

    def _nested(self, text: str, base: int) -> Parser:
        return Parser(
            text,
            self.cursor.src,
            base,
            semis=self.cursor.semis,
            tokens=self.cursor.tokens,
            depth=self.cursor.depth,
            checkpoint=self.checkpoint,
        )


def _link(node: Node, parent: Node | None) -> None:
    node.parent = parent
    for lst in node.body_lists():
        for child in lst:
            _link(child, node)
    for lst in node.substitutions():
        for child in lst:
            _link(child, node)
