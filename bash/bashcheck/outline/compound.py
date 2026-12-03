# python-kind: library
"""The compound commands, one parser for each.

They are `if`, `while`/`until`, `for`/`select`, `case`, `{ }` and `( )`.

One job each: every class parses one construct and records where its
keywords sit. They share only the small helpers of `Compound` (a
condition and a body). They are registered with `Commands` by the
keyword they start with.
"""
from __future__ import annotations

__all__ = [
    "CaseParser",
    "Compound",
    "ForParser",
    "GroupParser",
    "IfParser",
    "ParenParser",
    "WhileParser",
]


from bashcheck.outline.arithmetic import ArithmeticReader
from bashcheck.outline.kinds import (
    CASE_END,
    CLOSE,
    DO,
    DONE,
    ELIF,
    FI,
    IF,
    OP,
    OPEN,
    WORD,
)
from bashcheck.outline.nodes import Branch, CaseBranch, Node
from bashcheck.outline.pieces import Word
from bashcheck.outline.statements import Statements
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import Tok


class Compound:
    """What the parsers of compound commands share.

    Attributes:
        st: The token stream.
        lists: The parser of statement lists.
    """

    keywords: tuple[str, ...] = ()

    def __init__(self, stream: Stream, statements: Statements) -> None:
        self.st = stream
        self.lists = statements

    def parse(self, keyword: str) -> Node:
        """Parse the construct that starts at the next token.

        Every parser of a compound command replaces this method.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.

        Raises:
            NotImplementedError: Always, in this base class.
        """
        raise NotImplementedError

    def _condition(self, keyword: Tok, stop_word: str) -> list[Node]:
        """Read the condition before `then` or `do`.

        There must be at least one statement.

        Args:
            keyword: The token of `if`, `elif`, `while` or `until`.
            stop_word: The word that ends the condition.

        Returns:
            The statements of the condition.
        """
        st = self.st
        token = st.peek()
        starts_nothing = (
            token.kind == OP
            and token.value in (";", "&", "&&", "||", "|", CASE_END)
        ) or st.kw(token) == stop_word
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

    def _body(
        self,
        keyword: Tok,
        *,
        stop_words: tuple[str, ...] = (),
        stop_ops: tuple[str, ...] = (),
    ) -> list[Node]:
        """Read the statements after a keyword.

        The keyword is `then`, `else`, `do`, `{` or `(`. There must be
        at least one statement.

        Args:
            keyword: The token the statements follow.
            stop_words: The words that end the list.
            stop_ops: The operators that end the list.

        Returns:
            The statements.
        """
        body = self.lists.parse_list(stop_words=stop_words, stop_ops=stop_ops)
        if not body:
            raise self.st.err(
                keyword.start,
                f"`{keyword.value}` must be followed by a statement list",
            )
        return body


class IfParser(Compound):
    """Parses the `if` construct."""

    keywords = (IF,)

    def parse(self, keyword: str) -> Node:
        """Parse an `if` with its `elif` and `else` branches.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        t0 = st.take()
        node = st.node(IF, t0.start)
        node.branches, node.else_body, node.else_pos = [], None, None
        kw, kt = IF, t0
        while True:
            cond = self._condition(kt, "then")
            then = st.expect_kw("then", t0)
            body = self._body(then, stop_words=(ELIF, "else", FI))
            line, col = st.pos(kt.start)
            branch = Branch(kw, line, col, cond, body)
            branch.then_pos = st.pos(then.start)
            node.branches.append(branch)
            token = st.peek()
            keyword_found = st.kw(token)
            if keyword_found == ELIF:
                kw, kt = ELIF, st.take()
                continue
            if keyword_found == "else":
                node.else_pos = st.pos(token.start)
                st.take()
                node.else_body = self._body(token, stop_words=(FI,))
                node.close = st.pos(st.expect_kw(FI, t0).start)
                break
            node.close = st.pos(st.expect_kw(FI, t0).start)
            break
        return node


class WhileParser(Compound):
    """Parses `while` and `until` loops."""

    keywords = ("while", "until")

    def parse(self, keyword: str) -> Node:
        """Parse a `while` or `until` loop.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        t0 = st.take()
        node = st.node(keyword, t0.start)
        node.cond = self._condition(t0, DO)
        do = st.expect_kw(DO, t0)
        node.do_pos = st.pos(do.start)
        node.body = self._body(do, stop_words=(DONE,))
        node.close = st.pos(st.expect_kw(DONE, t0).start)
        return node


class ForParser(Compound):
    """Parses `for` and `select` loops.

    These are `for name in words; do ... done`, `select`, and the
    C-style `for ((init; cond; step))`.

    Attributes:
        arithmetic: Reads the C-style header.
    """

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
        """Parse a `for` or `select` loop.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        t0 = st.take()
        node = st.node(keyword, t0.start)
        node.var, node.items, node.arith, node.arith_parts = (
            None,
            None,
            None,
            [],
        )
        self._read_header(node, st.peek())
        token = st.peek()
        if token.kind == OP and token.value == ";":
            st.take()
        st.skip_newlines()
        do = st.expect_kw(DO, t0)
        node.do_pos = st.pos(do.start)
        node.body = self._body(do, stop_words=(DONE,))
        node.close = st.pos(st.expect_kw(DONE, t0).start)
        return node

    def _read_header(self, node: Node, token: Tok) -> None:
        """Read the header of a loop.

        It is the C-style `(( ... ))` header, or the loop variable and
        its `in` list.

        Args:
            node: The loop node, which is filled in.
            token: The first token of the header.
        """
        st = self.st
        if token.kind == OP and token.value == OPEN:
            taken = self.arithmetic.take()
            if taken is None:
                raise st.err(token.start, "expected '((' after for")
            node.arith, node.arith_parts = taken
            return
        word = st.take()
        if word.kind != WORD:
            raise st.err(word.start, "expected a loop variable")
        node.var = word.value
        st.skip_newlines()
        if st.kw(st.peek()) == "in":
            st.take()
            node.items = []
            while st.peek().kind == WORD:
                node.items.append(st.take().word)


class CaseParser(Compound):
    """Parses the `case` construct.

    It records the patterns, body and terminator of each branch, and
    where each sits.
    """

    keywords = ("case",)

    def parse(self, keyword: str) -> Node:
        """Parse a `case` construct.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        t0 = st.take()
        node = st.node("case", t0.start)
        subj = st.take()
        if subj.kind != WORD:
            raise st.err(subj.start, "expected a word after case")
        node.subject = subj.word
        st.skip_newlines()
        if st.kw(st.peek()) != "in":
            raise st.err(
                t0.start, "`case` must be followed by a word and `in`"
            )
        st.take()
        node.branches = []
        while True:
            st.skip_newlines()
            token = st.peek()
            if st.kw(token) == "esac":
                node.close = st.pos(token.start)
                st.take()
                break
            if token.kind == "eof":
                raise st.err(t0.start, "`case` must end with `esac`")
            node.branches.append(self._branch())
        return node

    def _branch(self) -> CaseBranch:
        st = self.st
        if st.is_op(st.peek(), OPEN):
            st.take()
        first = st.peek()
        patterns = self._patterns()
        close = st.take()
        if not (close.kind == OP and close.value == CLOSE):
            raise st.err(close.start, "expected ')' after case pattern")
        body = self.lists.parse_list(
            stop_words=("esac",), stop_ops=(CASE_END, ";&", ";;&")
        )
        term, term_pos = self._terminator()
        line, col = st.pos(first.start)
        return CaseBranch(
            patterns,
            body,
            term,
            line=line,
            col=col,
            term_pos=term_pos,
            paren_pos=st.pos(close.start),
        )

    def _patterns(self) -> list[Word]:
        """Read the patterns of a branch, separated by `|`.

        Returns:
            The pattern words.
        """
        st = self.st
        patterns = []
        more = True
        while more:
            word = st.take()
            if word.kind != WORD:
                raise st.err(word.start, "expected a case pattern")
            patterns.append(word.word)
            if st.is_op(st.peek(), "|"):
                st.take()
                continue
            more = False
        return patterns

    def _terminator(self) -> tuple[str | None, tuple[int, int] | None]:
        """Read `;;`, `;&` or `;;&` if it is next.

        Returns:
            The terminator and its position, or two Nones when the
            branch ends at `esac`.
        """
        st = self.st
        token = st.peek()
        if token.kind == OP and token.value in (CASE_END, ";&", ";;&"):
            position = st.pos(token.start)
            st.take()
            return token.value, position
        return None, None


class GroupParser(Compound):
    """Parses a brace group."""

    keywords = ("{",)

    def parse(self, keyword: str) -> Node:
        """Parse a brace group.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
        st = self.st
        t0 = st.take()
        node = st.node("group", t0.start)
        node.body = self._body(t0, stop_words=("}",))
        node.close = st.pos(st.expect_kw("}", t0).start)
        return node


class ParenParser(Compound):
    """Parses what starts with a parenthesis.

    `( ... )` is a subshell, and `(( ... ))` is arithmetic.

    Attributes:
        arithmetic: Reads `(( ... ))`.
    """

    keywords = (OPEN,)

    def __init__(
        self,
        stream: Stream,
        statements: Statements,
        arithmetic: ArithmeticReader,
    ) -> None:
        super().__init__(stream, statements)
        self.arithmetic = arithmetic

    def parse(self, keyword: str) -> Node:
        """Parse a subshell or an arithmetic command.

        Args:
            keyword: The reserved word the construct was chosen by.

        Returns:
            The node of the construct.
        """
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
        st.take()
        node = st.node("subshell", t0.start)
        node.body = self._body(t0, stop_ops=(CLOSE,))
        token = st.peek()
        if not (token.kind == OP and token.value == CLOSE):
            raise st.err(t0.start, "`(` must end with `)`")
        node.close = st.pos(token.start)
        st.take()
        return node
