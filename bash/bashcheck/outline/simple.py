# python-kind: library
"""Simple commands and function definitions.

`SimpleParser` reads assignments, words and redirections in any order.
`name()` after the first word makes it a function definition, which
`FunctionParser` finishes; `FunctionParser` also reads the `function
name { }` form.
"""
from __future__ import annotations

__all__ = ["FunctionParser", "SimpleParser"]

from typing import Callable

from bashcheck.outline.kinds import FUNCTION, OP, OPEN
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import ParseError
from bashcheck.outline.redirects import RedirectParser
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import ASSIGN, REDIR_OPS, Tok


class FunctionParser:
    """Parses function definitions.

    Attributes:
        st: The token stream.
        parse_command: Parses the body.
    """

    keywords = (FUNCTION,)

    def __init__(
        self, stream: Stream, parse_command: Callable[[], Node]
    ) -> None:
        self.st = stream
        self.parse_command = parse_command

    def parse(self, keyword: str) -> Node:
        """Parse `function name [()] body`.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        t0 = st.take()
        node = st.node(FUNCTION, t0.start)
        node.keyword_style = True
        name = st.take()
        if name.kind != "word":
            raise st.err(t0.start, "`function` must be followed by a name")
        node.name = name.value
        token = st.peek()
        if token.kind == OP and token.value == OPEN:
            st.take()
            close = st.take()
            if not (close.kind == OP and close.value == ")"):
                raise st.err(close.start, "expected ')'")
        st.skip_newlines()
        if st.peek().kind == "eof":
            raise st.err(t0.start, "a function must have a body")
        node.body_node = self.parse_command()
        return node

    def finish_definition(self, simple: Node) -> Node:
        """Parse the rest of `name () body`.

        The name has been read as a simple command, and the cursor is at
        the `(`.

        Args:
            simple: The command that holds the name.

        Returns:
            The function node.
        """
        st = self.st
        name_word = simple.words_[0]
        st.take()  # (
        close = st.take()
        if not (close.kind == OP and close.value == ")"):
            raise st.err(close.start, "expected ')' in function definition")
        node = Node(FUNCTION, name_word.line, name_word.col)
        node.name, node.keyword_style = name_word.text, False
        st.skip_newlines()
        if st.peek().kind == "eof":
            raise ParseError(
                name_word.line, name_word.col, "a function must have a body"
            )
        node.body_node = self.parse_command()
        return st.finish(node)


class SimpleParser:
    """Parses simple commands.

    Attributes:
        st: The token stream.
        redirects: Reads redirections.
        functions: Parses a definition found here.
    """

    def __init__(
        self,
        stream: Stream,
        redirects: RedirectParser,
        functions: FunctionParser,
    ) -> None:
        self.st = stream
        self.redirects = redirects
        self.functions = functions

    def parse(self) -> Node:
        """Parse a simple command or a `name ()` definition.

        Returns:
            The node.

        Raises:
            ParseError: If an inline assignment is an array.
        """
        st = self.st
        start = st.peek().start
        node = st.node("simple", start)
        node.assigns, node.words_, node.redirs = [], [], []
        while True:
            token = st.peek()
            if _is_redirect(token):
                node.redirs.append(self.redirects.parse())
                continue
            if token.kind != "word":
                break
            if _is_assignment(node, token):
                node.assigns.append(st.take().word)
                continue
            node.words_.append(st.take().word)
            if self._is_definition(node, st.peek()):
                return self.functions.finish_definition(node)
        first = node.assigns + node.words_
        if first:
            node.line, node.col = first[0].line, first[0].col
        _reject_inline_arrays(node)
        return st.finish(node)

    def _is_definition(self, node: Node, nxt: Tok) -> bool:
        """Say whether a function definition starts here.

        That is `name (` that is not `name ((`.

        Args:
            node: The command read so far.
            nxt: The next token.

        Returns:
            True if it does.
        """
        return (
            len(node.words_) == 1
            and not node.assigns
            and nxt.kind == OP
            and nxt.value == OPEN
            and not self.st.cursor.s.startswith(OPEN, nxt.end)
        )


def _is_redirect(token: Tok) -> bool:
    return token.kind == OP and token.value in REDIR_OPS


def _is_assignment(node: Node, token: Tok) -> bool:
    """Say whether a word is a `name=value` assignment.

    It must come before the command word.

    Args:
        node: The command read so far.
        token: The word.

    Returns:
        True if it is.
    """
    return (
        not node.words_
        and bool(ASSIGN.match(token.value))
        and token.word.parts[0].kind == "lit"
    )


def _reject_inline_arrays(node: Node) -> None:
    if node.words_:
        for assignment in node.assigns:
            if any(part.kind == "array" for part in assignment.parts):
                raise ParseError(
                    assignment.line,
                    assignment.col,
                    "inline variables cannot be arrays",
                )
