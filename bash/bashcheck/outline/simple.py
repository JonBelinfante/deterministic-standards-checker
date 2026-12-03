# python-kind: library
"""Simple commands and function definitions.

`SimpleParser` reads assignments, words and redirections in any order.
`name()` after the first word makes it a function definition, which
`FunctionParser` finishes; `FunctionParser` also reads the `function
name { }` form.
"""
from __future__ import annotations

from typing import Callable

from bashcheck.outline.nodes import Node, ParseError
from bashcheck.outline.redirects import RedirectParser
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import ASSIGN, REDIR_OPS


class FunctionParser:
    keywords = ("function",)

    def __init__(
        self, stream: Stream, parse_command: Callable[[], Node]
    ) -> None:
        self.st = stream
        self.parse_command = parse_command

    def parse(self, keyword: str) -> Node:
        """`function name [()] body`."""
        st = self.st
        t0 = st.next()
        node = st.node("function", t0.start)
        node.keyword_style = True
        name = st.next()
        if name.kind != "word":
            raise st.err(t0.start, "`function` must be followed by a name")
        node.name = name.value
        token = st.peek()
        if token.kind == "op" and token.value == "(":
            st.next()
            close = st.next()
            if not (close.kind == "op" and close.value == ")"):
                raise st.err(close.start, "expected ')'")
        st.skip_newlines()
        if st.peek().kind == "eof":
            raise st.err(t0.start, "a function must have a body")
        node.body_node = self.parse_command()
        return node

    def finish_definition(self, simple: Node) -> Node:
        """`name () body`: the name has been read as a simple command, and the cursor is at the `(`."""
        st = self.st
        name_word = simple.words_[0]
        st.next()  # (
        close = st.next()
        if not (close.kind == "op" and close.value == ")"):
            raise st.err(close.start, "expected ')' in function definition")
        node = Node("function", name_word.line, name_word.col)
        node.name, node.keyword_style = name_word.text, False
        st.skip_newlines()
        if st.peek().kind == "eof":
            raise ParseError(
                name_word.line, name_word.col, "a function must have a body"
            )
        node.body_node = self.parse_command()
        return st.finish(node)


class SimpleParser:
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
        """An array literal cannot be an inline assignment."""
        st = self.st
        start = st.peek().start
        node = st.node("simple", start)
        node.assigns, node.words_, node.redirs = [], [], []
        while True:
            token = st.peek()
            if self._is_redirect(token):
                node.redirs.append(self.redirects.parse())
                continue
            if token.kind != "word":
                break
            if self._is_assignment(node, token):
                node.assigns.append(st.next().word)
                continue
            node.words_.append(st.next().word)
            if self._is_definition(node, st.peek()):
                return self.functions.finish_definition(node)
        first = node.assigns + node.words_
        if first:
            node.line, node.col = first[0].line, first[0].col
        self._reject_inline_arrays(node)
        return st.finish(node)

    @staticmethod
    def _is_redirect(token) -> bool:
        return token.kind == "op" and token.value in REDIR_OPS

    @staticmethod
    def _is_assignment(node: Node, token) -> bool:
        """`name=value` before the command word."""
        return (
            not node.words_
            and bool(ASSIGN.match(token.value))
            and token.word.parts[0].kind == "lit"
        )

    def _is_definition(self, node: Node, nxt) -> bool:
        """`name (` that is not `name ((`: the start of a function definition."""
        return (
            len(node.words_) == 1
            and not node.assigns
            and nxt.kind == "op"
            and nxt.value == "("
            and not self.st.cursor.s.startswith("(", nxt.end)
        )

    @staticmethod
    def _reject_inline_arrays(node: Node) -> None:
        if node.words_:
            for assignment in node.assigns:
                if any(part.kind == "array" for part in assignment.parts):
                    raise ParseError(
                        assignment.line,
                        assignment.col,
                        "inline variables cannot be arrays",
                    )
