# python-kind: library
"""What an outline is made of: nodes, words, parts, redirects, comments.

Block tree ("outline") for Bash scripts, using only the Python standard
library.

The outline is the one shared structure that the structural rules read.
It records, for a whole file: every compound command and where it starts
and ends, every simple command with its words broken into quoted and
unquoted parts, redirections, here-document bodies, comments, and the
parent of every node.

It never runs, sources or evaluates the input. It reads no environment.

Node kinds and their fields
    script    body
    simple    assigns, words_, redirs          (words_[0] is the command word)
    pipeline  stages, negated, op_pos
    andor     items, ops, op_pos
    if        branches (kw 'if'/'elif', cond, body), else_body, else_pos
    while / until   cond, body
    for / select    var, items, arith, body
    case      subject, branches (patterns, body, terminator)
    group     body            ( { ...; } )
    subshell  body            ( ( ... ) )
    function  name, keyword_style, body_node
    time      body_node (None if `time` stands alone)
    arith     text            ( (( ... )) as a command )
    test      items           ( [[ ... ]] )
Every node also has: kind, line, col (1-based, col counted in bytes), end_line, parent, redirs, background.
"""
from __future__ import annotations

__all__ = [
    "Branch",
    "CaseBranch",
    "Comment",
    "ESCAPED",
    "Node",
    "ParseError",
    "Part",
    "Redirect",
    "Word",
]

import re
from typing import Callable, Iterator

from bashcheck.outline.kinds import (
    CASE,
    COL,
    FOR,
    FUNCTION,
    GROUP,
    LINE,
    LITERAL,
    PARTS,
    SELECT,
    TEXT,
)


ESCAPED = re.compile(r"\\(.)", flags=re.S)


class ParseError(Exception):
    def __init__(self, line: int, col: int, message: str) -> None:
        super().__init__(f"{line}:{col}: {message}")
        self.line, self.col, self.message = line, col, message


class Part:
    """One piece of a word.

    kind: lit | sq | dq | param | cmdsub | arith | backtick | ansic |
    procsub | array line, col: where the part starts in the file
    (1-based, col in bytes) inner: dq/param -> list[Part];
    cmdsub/procsub/backtick -> list[Node]; array -> list[Word]
    """

    __slots__ = (
        "kind",
        "start",
        "end",
        TEXT,
        "inner",
        LINE,
        COL,
        "end_line",
        "end_col",
        "file_start",
        "file_end",
    )

    def __init__(
        self,
        kind: str,
        start: int,
        end: int,
        text: str,
        inner: list[object] | None = None,
        *,
        line: int = 0,
        col: int = 0,
    ) -> None:
        self.kind, self.start, self.end, self.text, self.inner = (
            kind,
            start,
            end,
            text,
            inner,
        )
        self.line, self.col = line, col  # position in the file, in bytes
        self.end_line, self.end_col = (
            line,
            col,
        )  # position of the last character (set for arrays)
        self.file_start, self.file_end = (
            start,
            end,
        )  # character offsets in the whole file

    def __repr__(self) -> str:
        return f"Part({self.kind},{self.text!r})"


class Word:
    __slots__ = (PARTS, "start", "end", TEXT, LINE, COL)

    def __init__(
        self,
        parts: list[Part],
        start: int,
        end: int,
        text: str,
        *,
        line: int,
        col: int,
    ) -> None:
        self.parts, self.start, self.end, self.text, self.line, self.col = (
            parts,
            start,
            end,
            text,
            line,
            col,
        )

    def is_plain(self) -> bool:
        """True if the word is a single unquoted literal (a possible reserved word)."""
        return len(self.parts) == 1 and self.parts[0].kind == LITERAL

    def static_value(self) -> str | None:
        """The word's value if it has no expansions, else None."""
        out = []
        for part in self.parts:
            text = _plain_text(part)
            if text is None:
                return None
            out.append(text)
        return "".join(out)

    def __repr__(self) -> str:
        return f"Word({self.text!r})"


def _plain_text(part: Part) -> str | None:
    """The unescaped text of one plain part (literal or quoted literal), or None if it has an expansion."""
    if part.kind == LITERAL:
        return _unescape(part.text)
    if part.kind == "sq":
        return part.text[1:-1]
    if part.kind == "dq" and all(
        inner.kind == LITERAL for inner in part.inner
    ):
        return "".join(_unescape(inner.text) for inner in part.inner)
    return None


def _unescape(text: str) -> str:
    return ESCAPED.sub(r"\1", text)


class Redirect:
    __slots__ = ("op", "fd", "target", LINE, COL, "heredoc")

    def __init__(self, op: str, fd: str | None, line: int, col: int) -> None:
        self.op, self.fd, self.line, self.col = op, fd, line, col
        self.target: Word | None = None
        self.heredoc: dict[str, object] | None = (
            None  # delimiter, quoted, strip_tabs, body, body_line, end_line, parts
        )


class Comment:
    __slots__ = (LINE, COL, TEXT, "own_line")

    def __init__(
        self, line: int, col: int, text: str, *, own_line: bool
    ) -> None:
        self.line, self.col, self.text, self.own_line = (
            line,
            col,
            text,
            own_line,
        )


class Node:
    def __init__(self, kind: str, line: int, col: int) -> None:
        self.kind = kind
        self.line, self.col, self.end_line = line, col, line
        self.parent: Node | None = None
        self.redirs: list[Redirect] = []
        self.background = False
        self.close: tuple[int, int] | None = (
            None  # line, col of fi / done / esac / } / ) / ]]
        )
        self.semicolon: tuple[int, int] | None = (
            None  # line, col of the ; that ends this statement
        )
        self.do_pos: tuple[int, int] | None = None  # line, col of `do` (loops)

    # -- structure helpers
    # -------------------------------------------------
    def body_lists(self) -> Iterator[list[Node]]:
        """The lists of child statements this node holds, in source order:
        a block's body, the condition and body of each branch, the
        stages of a pipeline, and so on."""
        lists = _BODY_LISTS.get(self.kind)
        if lists is not None:
            yield from lists(self)

    def children(self) -> Iterator[Node]:
        for lst in self.body_lists():
            yield from lst

    def words(self) -> Iterator[Word]:
        """Every word that belongs directly to this node."""
        kind = self.kind
        if kind == "simple":
            yield from self.assigns
            yield from self.words_
        elif kind in (FOR, SELECT):
            yield from _loop_words(self)
        elif kind == CASE:
            yield from _case_words(self)
        elif kind == "test":
            yield from _test_words(self)
        elif kind == "arith":
            yield Word(
                self.parts, 0, 0, self.text, line=self.line, col=self.col
            )
        for redirect in self.redirs:
            yield redirect.target

    def substitutions(self) -> Iterator[list[Node]]:
        """Statement lists inside this node's own words and here-document bodies."""
        for word in self.words():
            yield from _word_subs(word.parts)
        for redirect in self.redirs:
            if redirect.heredoc is not None and redirect.heredoc.get(PARTS):
                yield from _word_subs(redirect.heredoc[PARTS])

    def walk_outside_functions(self) -> Iterator[Node]:
        """This node and its descendants, but not the body of a function: a
        function node is yielded, not entered (its body is code inside a
        function, which the rules that read the top level do not judge).
        """
        yield self
        if self.kind == FUNCTION:
            return
        for child in self.children():
            yield from child.walk_outside_functions()
        for lst in self.substitutions():
            for node in lst:
                yield from node.walk_outside_functions()

    def memo(self, key: str, build: Callable[[], object]) -> object:
        """A fact about this subtree that several rules need, worked out once: `build()` runs the first time `key` is asked for."""
        cache = self.__dict__.setdefault("_memo", {})
        if key not in cache:
            cache[key] = build()
        return cache[key]

    def walk(self, *, into_substitutions: bool = True) -> Iterator[Node]:
        """This node and every descendant, depth first, in source order (the nodes of the substitutions after the children)."""
        found: list[Node] = []
        self._collect(found, into_substitutions=into_substitutions)
        return iter(found)

    def _collect(self, found: list[Node], *, into_substitutions: bool) -> None:
        found.append(self)
        for child in self.children():
            child._collect(found, into_substitutions=into_substitutions)
        if into_substitutions:
            for lst in self.substitutions():
                for node in lst:
                    node._collect(found, into_substitutions=into_substitutions)

    @property
    def depth_in_function(self) -> int:
        """Number of enclosing compound blocks since the nearest function (LAY-007)."""
        depth, ancestor = 0, self.parent
        while ancestor is not None and ancestor.kind not in (
            FUNCTION,
            "script",
        ):
            is_function_body = (
                ancestor.kind == GROUP
                and ancestor.parent is not None
                and ancestor.parent.kind == FUNCTION
            )
            if (
                ancestor.kind
                in (
                    "if",
                    "while",
                    "until",
                    FOR,
                    SELECT,
                    CASE,
                    GROUP,
                    "subshell",
                )
                and not is_function_body
            ):
                depth += 1
            ancestor = ancestor.parent
        return depth

    def __repr__(self) -> str:
        return f"<{self.kind} {self.line}:{self.col}>"


def _test_words(node: Node) -> Iterator[Word]:
    yield from (item for item in node.items if isinstance(item, Word))


def _loop_words(node: Node) -> Iterator[Word]:
    if node.items:
        yield from node.items
    if node.arith_parts:
        yield Word(
            node.arith_parts, 0, 0, node.arith, line=node.line, col=node.col
        )


def _case_words(node: Node) -> Iterator[Word]:
    yield node.subject
    for branch in node.branches:
        yield from branch.patterns


def _block_lists(node: Node) -> Iterator[list[Node]]:
    yield node.body


def _if_lists(node: Node) -> Iterator[list[Node]]:
    for branch in node.branches:
        yield branch.cond
        yield branch.body
    if node.else_body is not None:
        yield node.else_body


def _loop_lists(node: Node) -> Iterator[list[Node]]:
    yield node.cond
    yield node.body


def _case_lists(node: Node) -> Iterator[list[Node]]:
    for branch in node.branches:
        yield branch.body


def _function_lists(node: Node) -> Iterator[list[Node]]:
    yield [node.body_node]


def _time_lists(node: Node) -> Iterator[list[Node]]:
    if node.body_node is not None:
        yield [node.body_node]


def _pipeline_lists(node: Node) -> Iterator[list[Node]]:
    yield node.stages


def _andor_lists(node: Node) -> Iterator[list[Node]]:
    yield node.items


# Which child statements each kind of node holds.
_BODY_LISTS = {
    "script": _block_lists,
    GROUP: _block_lists,
    "subshell": _block_lists,
    FOR: _block_lists,
    SELECT: _block_lists,
    "if": _if_lists,
    "while": _loop_lists,
    "until": _loop_lists,
    CASE: _case_lists,
    FUNCTION: _function_lists,
    "time": _time_lists,
    "pipeline": _pipeline_lists,
    "andor": _andor_lists,
}


class Branch:
    """An if/elif branch."""

    def __init__(
        self, kw: str, line: int, col: int, cond: list[Node], body: list[Node]
    ) -> None:
        self.kw, self.line, self.col, self.cond, self.body = (
            kw,
            line,
            col,
            cond,
            body,
        )
        self.then_pos: tuple[int, int] | None = None  # line, col of `then`


class CaseBranch:
    def __init__(
        self,
        patterns: list[Word],
        body: list[Node],
        terminator: str | None,
        *,
        line: int,
        col: int,
        term_pos: tuple[int, int] | None = None,
        paren_pos: tuple[int, int] | None = None,
    ) -> None:
        self.patterns, self.body, self.terminator, self.line, self.col = (
            patterns,
            body,
            terminator,
            line,
            col,
        )
        self.term_pos = term_pos  # line, col of ;; ;& ;;&
        self.paren_pos = paren_pos  # line, col of the ) that ends the patterns


def _word_subs(parts: list[Part]) -> Iterator[list[Node]]:
    for part in parts:
        if part.kind in ("cmdsub", "procsub", "backtick"):
            yield part.inner
        elif part.kind in ("dq", "param", "arith"):
            yield from _word_subs(part.inner)
        elif part.kind == "array":
            for word in part.inner:
                yield from _word_subs(word.parts)
