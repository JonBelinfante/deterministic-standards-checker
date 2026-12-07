# python-kind: library
"""Statement lists: commands and what joins them.

They are joined by `;`, `&`, newlines, `&&`, `||` and `|`.

One job: group commands into lists, and-or chains and pipelines. What a
single command is belongs to `commands.py`; this module is given a
function that parses one.
"""
from __future__ import annotations

__all__ = ["Statements"]

from typing import Callable

from bashcheck.outline.kinds import (
    AND_THEN,
    BACKGROUND,
    END_OF_FILE,
    OP,
    OR_ELSE,
)
from bashcheck.outline.nodes import Node
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import CLOSERS, REDIR_OPS, Tok


class Statements:
    """Groups commands into lists, chains and pipelines.

    Attributes:
        st: The token stream.
        parse_command: Parses one command.
    """

    def __init__(
        self, stream: Stream, parse_command: Callable[[], Node]
    ) -> None:
        self.st = stream
        self.parse_command = parse_command

    def parse_list(
        self, stop_words: tuple[str, ...] = (), stop_ops: tuple[str, ...] = ()
    ) -> list[Node]:
        """Parse statements up to a stop or the end.

        A statement ends at `;`, `&`, a newline or the end; `&` marks a
        background job. Anything else after a statement is an error.

        Args:
            stop_words: The words that end the list.
            stop_ops: The operators that end the list.

        Returns:
            The statements.
        """
        st = self.st
        st.cursor.enter(st.cursor.i)
        out: list[Node] = []
        while True:
            st.skip_newlines()
            token = st.peek()
            if self._stops_before(token, stop_words, stop_ops):
                break
            kw = st.kw(token)
            if kw in CLOSERS:
                raise st.err(token.start, f"unexpected {kw!r}")
            node = self.parse_and_or()
            out.append(node)
            if self._ends_list_after(node, stop_words, stop_ops):
                break
        st.cursor.leave()
        return out

    def _stops_before(
        self,
        token: Tok,
        stop_words: tuple[str, ...],
        stop_ops: tuple[str, ...],
    ) -> bool:
        """Say whether the list ends before a token.

        Args:
            token: The next token.
            stop_words: The words that end the list.
            stop_ops: The operators that end the list.

        Returns:
            True at the end of the text, a stop operator or a stop word.
        """
        stops = token.kind == END_OF_FILE or (
            token.kind == OP and token.value in stop_ops
        )
        return stops or self.st.kw(token) in stop_words

    def _ends_list_after(
        self,
        node: Node,
        stop_words: tuple[str, ...],
        stop_ops: tuple[str, ...],
    ) -> bool:
        """Consume what ends a statement.

        This is `;`, `&` or a newline.

        Args:
            node: The statement.
            stop_words: The words that end the list.
            stop_ops: The operators that end the list.

        Returns:
            True when the list ends here instead.

        Raises:
            ParseError: If something else follows the statement.
        """
        st = self.st
        token = st.peek()
        if token.kind == OP and token.value in (";", BACKGROUND):
            if token.value == BACKGROUND:
                node.background = True
            else:
                node.semicolon = st.pos(token.start)
            st.take()
            return False
        if token.kind == "nl":
            st.take()
            return False
        if self._stops_before(token, stop_words, stop_ops):
            return True
        raise st.err(token.start, f"unexpected {token.value!r}")

    def parse_and_or(self) -> Node:
        """Parse pipelines joined by `&&` and `||`.

        Returns:
            The node.
        """
        st = self.st
        first = self.parse_pipeline()
        token = st.peek()
        if not (token.kind == OP and token.value in (AND_THEN, OR_ELSE)):
            return first
        node = Node("andor", first.line, first.col)
        node.items, node.ops, node.op_pos = [first], [], []
        while token.kind == OP and token.value in (AND_THEN, OR_ELSE):
            st.take()
            node.ops.append(token.value)
            node.op_pos.append(st.pos(token.start))
            self._needs_command_after(token)
            node.items.append(self.parse_pipeline())
            token = st.peek()
        return st.finish(node)

    def parse_pipeline(self) -> Node:
        """Parse commands joined by pipes.

        Returns:
            The node.
        """
        st = self.st
        token = st.peek()
        if _is_time(token):
            return self._parse_time()
        negated = False
        start = token.start
        if st.kw(token) == "!":
            st.take()
            negated = True
        first = self.parse_command()
        token = st.peek()
        if not negated and not _is_pipe(token):
            return first
        node = st.node("pipeline", start)
        node.stages, node.negated, node.op_pos = [first], negated, []
        while _is_pipe(token):
            st.take()
            node.op_pos.append(st.pos(token.start))
            self._needs_command_after(token)
            node.stages.append(self.parse_command())
            token = st.peek()
        return st.finish(node)

    def _parse_time(self) -> Node:
        """Parse `time [-p] pipeline`.

        `time` is a keyword that wraps the command after it.

        Returns:
            The `time` node.
        """
        st = self.st
        t0 = st.take()
        node = st.node("time", t0.start)
        token = st.peek()
        if token.kind == "word" and token.value == "-p":
            st.take()
            token = st.peek()
        ends = token.kind in ("nl", END_OF_FILE) or (
            token.kind == OP
            and token.value in (";", BACKGROUND, ")", AND_THEN, OR_ELSE)
        )
        node.body_node = None if ends else self.parse_pipeline()
        return st.finish(node)

    def _needs_command_after(self, operator: Tok) -> None:
        """Require a command after `|`, `&&` or `||`.

        Newlines may come first. Without a command, the operator is
        where the error is.

        Args:
            operator: The token of the operator.
        """
        st = self.st
        st.skip_newlines()
        token = st.peek()
        ends = (
            token.kind == END_OF_FILE
            or st.kw(token) in CLOSERS
            or (
                token.kind == OP
                and token.value not in ("(",)
                and token.value not in REDIR_OPS
            )
        )
        if ends:
            raise st.err(
                operator.start,
                f"`{operator.value}` must be followed by a statement",
            )


def _is_time(token: Tok) -> bool:
    return (
        token.kind == "word"
        and token.word.is_plain()
        and token.value == "time"
    )


def _is_pipe(token: Tok) -> bool:
    return token.kind == OP and token.value in ("|", "|&")
