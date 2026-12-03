# python-kind: library
"""Statement lists: commands joined by `;`, `&`, newlines, `&&`, `||` and
`|`.

One job: group commands into lists, and-or chains and pipelines. What a
single command is belongs to `commands.py`; this module is given a
function that parses one.
"""
from __future__ import annotations

from typing import Callable

from bashcheck.outline.nodes import Node
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import CLOSERS, REDIR_OPS, Tok


class Statements:
    def __init__(
        self, stream: Stream, parse_command: Callable[[], Node]
    ) -> None:
        self.st = stream
        self.parse_command = parse_command

    def parse_list(self, stop_words=(), stop_ops=()) -> list[Node]:
        """Parse statements until a stop word, a stop operator or the end
        of the text. A statement ends at `;`, `&`, a newline or the end;
        `&` marks a background job. Anything else after a statement is
        an error.
        """
        st = self.st
        st.cursor.enter(st.cursor.i)
        out: list[Node] = []
        while True:
            st.skip_newlines()
            t = st.peek()
            if self._stops_before(t, stop_words, stop_ops):
                break
            kw = st.kw(t)
            if kw in CLOSERS:
                raise st.err(t.start, f"unexpected {kw!r}")
            node = self.parse_and_or()
            out.append(node)
            if self._ends_list_after(node, stop_words, stop_ops):
                break
        st.cursor.leave()
        return out

    def _stops_before(self, t, stop_words, stop_ops) -> bool:
        """The list ends before this token: the end of the text, a stop operator or a stop word."""
        stops = t.kind == "eof" or (t.kind == "op" and t.value in stop_ops)
        return stops or self.st.kw(t) in stop_words

    def _ends_list_after(self, node: Node, stop_words, stop_ops) -> bool:
        """Consume what ends the statement (`;`, `&` or a newline); True when the list ends here instead."""
        st = self.st
        t = st.peek()
        if t.kind == "op" and t.value in (";", "&"):
            if t.value == "&":
                node.background = True
            else:
                node.semicolon = st.pos(t.start)
            st.next()
            return False
        if t.kind == "nl":
            st.next()
            return False
        if self._stops_before(t, stop_words, stop_ops):
            return True
        raise st.err(t.start, f"unexpected {t.value!r}")

    def parse_and_or(self) -> Node:
        st = self.st
        first = self.parse_pipeline()
        t = st.peek()
        if not (t.kind == "op" and t.value in ("&&", "||")):
            return first
        node = Node("andor", first.line, first.col)
        node.items, node.ops, node.op_pos = [first], [], []
        while t.kind == "op" and t.value in ("&&", "||"):
            st.next()
            node.ops.append(t.value)
            node.op_pos.append(st.pos(t.start))
            self._needs_command_after(t)
            node.items.append(self.parse_pipeline())
            t = st.peek()
        return st.finish(node)

    def parse_pipeline(self) -> Node:
        st = self.st
        t = st.peek()
        if self._is_time(t):
            return self._parse_time()
        negated = False
        start = t.start
        if st.kw(t) == "!":
            st.next()
            negated = True
        first = self.parse_command()
        t = st.peek()
        if not negated and not self._is_pipe(t):
            return first
        node = st.node("pipeline", start)
        node.stages, node.negated, node.op_pos = [first], negated, []
        while self._is_pipe(t):
            st.next()
            node.op_pos.append(st.pos(t.start))
            self._needs_command_after(t)
            node.stages.append(self.parse_command())
            t = st.peek()
        return st.finish(node)

    @staticmethod
    def _is_time(t) -> bool:
        return t.kind == "word" and t.word.is_plain() and t.value == "time"

    @staticmethod
    def _is_pipe(t) -> bool:
        return t.kind == "op" and t.value in ("|", "|&")

    def _parse_time(self) -> Node:
        """`time [-p] pipeline`: a keyword that wraps the command after it."""
        st = self.st
        t0 = st.next()
        node = st.node("time", t0.start)
        t = st.peek()
        if t.kind == "word" and t.value == "-p":
            st.next()
            t = st.peek()
        ends = t.kind in ("nl", "eof") or (
            t.kind == "op" and t.value in (";", "&", ")", "&&", "||")
        )
        node.body_node = None if ends else self.parse_pipeline()
        return st.finish(node)

    def _needs_command_after(self, operator: Tok) -> None:
        """After | && || (and any newlines) there must be a command, or the operator is where the error is."""
        st = self.st
        st.skip_newlines()
        t = st.peek()
        ends = (
            t.kind == "eof"
            or st.kw(t) in CLOSERS
            or (
                t.kind == "op"
                and t.value not in ("(",)
                and t.value not in REDIR_OPS
            )
        )
        if ends:
            raise st.err(
                operator.start,
                f"`{operator.value}` must be followed by a statement",
            )
