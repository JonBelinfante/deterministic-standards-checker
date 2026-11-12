"""Statement lists: commands joined by `;`, `&`, newlines, `&&`, `||` and `|`.

One job: group commands into lists, and-or chains and pipelines. What a single command is belongs to
`commands.py`; this module is given a function that parses one.
"""
from __future__ import annotations

from typing import Callable

from .nodes import Node
from .stream import Stream
from .tokens import CLOSERS, REDIR_OPS, Tok


class Statements:
    def __init__(self, stream: Stream, parse_command: Callable[[], Node]) -> None:
        self.st = stream
        self.parse_command = parse_command

    def parse_list(self, stop_words=(), stop_ops=()) -> list[Node]:
        """Parse statements until a stop word, a stop operator or the end of the text. A statement ends at `;`,
        `&`, a newline or the end; `&` marks a background job. Anything else after a statement is an error."""
        st = self.st
        st.cursor.enter(st.cursor.i)
        out: list[Node] = []
        while True:
            st.skip_newlines()
            t = st.peek()
            if t.kind == "eof":
                break
            if t.kind == "op" and t.value in stop_ops:
                break
            kw = st.kw(t)
            if kw in stop_words:
                break
            if kw in CLOSERS:
                raise st.err(t.start, f"unexpected {kw!r}")
            node = self.parse_and_or()
            out.append(node)
            t = st.peek()
            if t.kind == "op" and t.value in (";", "&"):
                if t.value == "&":
                    node.background = True
                else:
                    node.semicolon = st.pos(t.start)
                st.next()
            elif t.kind == "nl":
                st.next()
            elif t.kind == "op" and t.value in stop_ops:
                pass
            elif t.kind == "eof" or st.kw(t) in stop_words:
                pass
            elif t.kind == "op" and t.value in (";;", ";&", ";;&", ")"):
                if t.value not in stop_ops:
                    raise st.err(t.start, f"unexpected {t.value!r}")
            else:
                raise st.err(t.start, f"unexpected {t.value!r}")
        st.cursor.leave()
        return out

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
        if t.kind == "word" and t.word.is_plain() and t.value == "time":
            return self._parse_time()
        negated = False
        start = t.start
        if st.kw(t) == "!":
            st.next()
            negated = True
        first = self.parse_command()
        t = st.peek()
        if not negated and not (t.kind == "op" and t.value in ("|", "|&")):
            return first
        node = st.node("pipeline", start)
        node.stages, node.negated, node.op_pos = [first], negated, []
        while t.kind == "op" and t.value in ("|", "|&"):
            st.next()
            node.op_pos.append(st.pos(t.start))
            self._needs_command_after(t)
            node.stages.append(self.parse_command())
            t = st.peek()
        return st.finish(node)

    def _parse_time(self) -> Node:
        """`time [-p] pipeline`: a keyword that wraps the command after it."""
        st = self.st
        t0 = st.next()
        node = st.node("time", t0.start)
        t = st.peek()
        if t.kind == "word" and t.value == "-p":
            st.next()
            t = st.peek()
        ends = t.kind in ("nl", "eof") or (t.kind == "op" and t.value in (";", "&", ")", "&&", "||"))
        node.body_node = None if ends else self.parse_pipeline()
        return st.finish(node)

    def _needs_command_after(self, operator: Tok) -> None:
        """After | && || (and any newlines) there must be a command, or the operator is where the error is."""
        st = self.st
        st.skip_newlines()
        t = st.peek()
        ends = t.kind == "eof" or st.kw(t) in CLOSERS or (
            t.kind == "op" and t.value not in ("(",) and t.value not in REDIR_OPS)
        if ends:
            raise st.err(operator.start, f"`{operator.value}` must be followed by a statement")
