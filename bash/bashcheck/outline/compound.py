# python-kind: library
"""Compound commands: `if`, `while`/`until`, `for`/`select`, `case`, `{ }`
and `( )`.

One job each: every class parses one construct and records where its
keywords sit. They share only the small helpers of `Compound` (a
condition and a body). They are registered with `Commands` by the
keyword they start with.
"""
from __future__ import annotations

from bashcheck.outline.arithmetic import ArithmeticReader
from bashcheck.outline.nodes import Branch, CaseBranch, Node
from bashcheck.outline.statements import Statements
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import Tok


class Compound:
    keywords: tuple = ()

    def __init__(self, stream: Stream, statements: Statements) -> None:
        self.st = stream
        self.lists = statements

    def parse(self, keyword: str) -> Node:
        """Parse the construct that starts at the next token; `keyword` is the word it was chosen by."""
        raise NotImplementedError

    def _condition(self, keyword: Tok, stop_word: str) -> list[Node]:
        """The statements between `if`/`elif`/`while`/`until` and `then`/`do`. There must be at least one."""
        st = self.st
        t = st.peek()
        starts_nothing = (
            t.kind == "op" and t.value in (";", "&", "&&", "||", "|", ";;")
        ) or st.kw(t) == stop_word
        cond = (
            []
            if starts_nothing
            else self.lists.parse_list(stop_words=(stop_word,))
        )
        if not cond:
            raise st.err(
                keyword.start,
                f"`{keyword.value}` must be followed by a condition",
            )
        return cond

    def _body(self, keyword: Tok, *, stop_words=(), stop_ops=()) -> list[Node]:
        """The statements after `keyword` (then, else, do, {, (). There must be at least one."""
        body = self.lists.parse_list(stop_words=stop_words, stop_ops=stop_ops)
        if not body:
            raise self.st.err(
                keyword.start,
                f"`{keyword.value}` must be followed by a statement list",
            )
        return body


class IfParser(Compound):
    keywords = ("if",)

    def parse(self, keyword: str) -> Node:
        st = self.st
        t0 = st.next()
        node = st.node("if", t0.start)
        node.branches, node.else_body, node.else_pos = [], None, None
        kw, kt = "if", t0
        while True:
            cond = self._condition(kt, "then")
            then = st.expect_kw("then", t0)
            body = self._body(then, stop_words=("elif", "else", "fi"))
            line, col = st.pos(kt.start)
            branch = Branch(kw, line, col, cond, body)
            branch.then_pos = st.pos(then.start)
            node.branches.append(branch)
            t = st.peek()
            k = st.kw(t)
            if k == "elif":
                kw, kt = "elif", st.next()
                continue
            if k == "else":
                node.else_pos = st.pos(t.start)
                st.next()
                node.else_body = self._body(t, stop_words=("fi",))
                node.close = st.pos(st.expect_kw("fi", t0).start)
                break
            node.close = st.pos(st.expect_kw("fi", t0).start)
            break
        return node


class WhileParser(Compound):
    keywords = ("while", "until")

    def parse(self, keyword: str) -> Node:
        st = self.st
        t0 = st.next()
        node = st.node(keyword, t0.start)
        node.cond = self._condition(t0, "do")
        do = st.expect_kw("do", t0)
        node.do_pos = st.pos(do.start)
        node.body = self._body(do, stop_words=("done",))
        node.close = st.pos(st.expect_kw("done", t0).start)
        return node


class ForParser(Compound):
    """`for name in words; do ... done`, `select`, and the C-style `for ((init; cond; step))`."""

    keywords = ("for", "select")

    def __init__(
        self,
        stream: Stream,
        statements: Statements,
        arithmetic: ArithmeticReader,
    ) -> None:
        super().__init__(stream, statements)
        self.arithmetic = arithmetic

    def parse(self, keyword: str) -> Node:
        st = self.st
        t0 = st.next()
        node = st.node(keyword, t0.start)
        node.var, node.items, node.arith, node.arith_parts = (
            None,
            None,
            None,
            [],
        )
        self._read_header(node, st.peek())
        t = st.peek()
        if t.kind == "op" and t.value == ";":
            st.next()
        st.skip_newlines()
        do = st.expect_kw("do", t0)
        node.do_pos = st.pos(do.start)
        node.body = self._body(do, stop_words=("done",))
        node.close = st.pos(st.expect_kw("done", t0).start)
        return node

    def _read_header(self, node: Node, t) -> None:
        """The C-style `(( ... ))` header, or the loop variable and its `in` list."""
        st = self.st
        if t.kind == "op" and t.value == "(":
            taken = self.arithmetic.take()
            if taken is None:
                raise st.err(t.start, "expected '((' after for")
            node.arith, node.arith_parts = taken
            return
        w = st.next()
        if w.kind != "word":
            raise st.err(w.start, "expected a loop variable")
        node.var = w.value
        st.skip_newlines()
        if st.kw(st.peek()) == "in":
            st.next()
            node.items = []
            while st.peek().kind == "word":
                node.items.append(st.next().word)


class CaseParser(Compound):
    """`case word in pattern) body ;; ... esac`: the patterns, body and
    terminator of each branch, and where each sits."""

    keywords = ("case",)

    def parse(self, keyword: str) -> Node:
        st = self.st
        t0 = st.next()
        node = st.node("case", t0.start)
        subj = st.next()
        if subj.kind != "word":
            raise st.err(subj.start, "expected a word after case")
        node.subject = subj.word
        st.skip_newlines()
        if st.kw(st.peek()) != "in":
            raise st.err(
                t0.start, "`case` must be followed by a word and `in`"
            )
        st.next()
        node.branches = []
        while True:
            st.skip_newlines()
            t = st.peek()
            if st.kw(t) == "esac":
                node.close = st.pos(t.start)
                st.next()
                break
            if t.kind == "eof":
                raise st.err(t0.start, "`case` must end with `esac`")
            node.branches.append(self._branch())
        return node

    def _branch(self) -> CaseBranch:
        st = self.st
        if st.is_op(st.peek(), "("):
            st.next()
        first = st.peek()
        patterns = self._patterns()
        close = st.next()
        if not (close.kind == "op" and close.value == ")"):
            raise st.err(close.start, "expected ')' after case pattern")
        body = self.lists.parse_list(
            stop_words=("esac",), stop_ops=(";;", ";&", ";;&")
        )
        term, term_pos = self._terminator()
        line, col = st.pos(first.start)
        return CaseBranch(
            patterns, body, term, line, col, term_pos, st.pos(close.start)
        )

    def _patterns(self) -> list:
        """The patterns of a branch, separated by `|`."""
        st = self.st
        patterns = []
        more = True
        while more:
            w = st.next()
            if w.kind != "word":
                raise st.err(w.start, "expected a case pattern")
            patterns.append(w.word)
            if st.is_op(st.peek(), "|"):
                st.next()
                continue
            more = False
        return patterns

    def _terminator(self) -> tuple:
        """(`;;`, `;&` or `;;&`, its position), or (None, None) when the branch ends at `esac`."""
        st = self.st
        t = st.peek()
        if t.kind == "op" and t.value in (";;", ";&", ";;&"):
            position = st.pos(t.start)
            st.next()
            return t.value, position
        return None, None


class GroupParser(Compound):
    keywords = ("{",)

    def parse(self, keyword: str) -> Node:
        st = self.st
        t0 = st.next()
        node = st.node("group", t0.start)
        node.body = self._body(t0, stop_words=("}",))
        node.close = st.pos(st.expect_kw("}", t0).start)
        return node


class ParenParser(Compound):
    """`( ... )` is a subshell, and `(( ... ))` is arithmetic."""

    keywords = ("(",)

    def __init__(
        self,
        stream: Stream,
        statements: Statements,
        arithmetic: ArithmeticReader,
    ) -> None:
        super().__init__(stream, statements)
        self.arithmetic = arithmetic

    def parse(self, keyword: str) -> Node:
        st = self.st
        t0 = st.peek()
        taken = self.arithmetic.take()
        if taken is not None:
            text, parts = taken
            if not text.strip():
                raise st.err(
                    t0.start, "`((` must contain an arithmetic expression"
                )
            node = st.node("arith", t0.start)
            node.text = text
            node.parts = parts
            return node
        st.next()
        node = st.node("subshell", t0.start)
        node.body = self._body(t0, stop_ops=(")",))
        t = st.peek()
        if not (t.kind == "op" and t.value == ")"):
            raise st.err(t0.start, "`(` must end with `)`")
        node.close = st.pos(t.start)
        st.next()
        return node
