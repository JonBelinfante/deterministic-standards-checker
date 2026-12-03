# python-kind: library
"""Where each line of a script belongs (the shared model behind FMT-001,
002, 004 and 005).

FMT-001, FMT-002, FMT-004 and FMT-005 all ask the same question: is this
line indented as the standard says? The answer comes from the shape of
the script, so it is worked out once, here, and each rule judges its own
part of it.

Every line is measured against where it *should* be (the expected indent
of its opener), not where the opener happens to be. One misplaced opener
is therefore one finding for the opener, plus one for each line it drags
out of place, which is also what the formatter reports.

A line indented with a tab is left to LAY-001, so it is never judged
here.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from bashcheck.outline import Node, Outline, Word

BROKEN_CONTINUATION = re.compile(
    r"\\[ \t]+$"
)  # a backslash, then spaces, then the end of the line


@dataclass(frozen=True)
class Expectation:
    """A line that starts something, and how far in it should be."""

    rule: str  # FMT-001, FMT-002 or FMT-004
    line: int
    want: int  # spaces
    what: str  # "a command in this block"


def chain_items(node: Node) -> list[Node]:
    return node.items if node.kind == "andor" else node.stages


def end_line(word: Word) -> int:
    return word.line + word.text.count("\n")


class IndentPlan:
    def __init__(self, tree: Outline, lines: list[str]) -> None:
        self.tree = tree
        self.lines = lines
        self.exp: dict[int, int] = {}  # line -> indent it should have
        self.expectations: list[Expectation] = []
        # Positions where an operator starts a line, in the order the
        # formatter finds them (FMT-004).
        self.operator_events: list[tuple[int, int]] = []
        self._operator_lines = set()
        self._indentation()
        self._continuations()

    # -- facts about physical lines
    # -------------------------------------------------
    def indent(self, line: int) -> int:
        text = self.lines[line - 1]
        return len(text) - len(text.lstrip(" "))

    def leading(self, line: int) -> str:
        text = self.lines[line - 1]
        return text[: len(text) - len(text.lstrip(" \t"))]

    def first_on_line(self, line: int, col: int) -> bool:
        return self.lines[line - 1][: col - 1].strip() == ""

    def expected(self, line: int) -> int:
        """Where this line belongs: its checked position, else where it is."""
        return self.exp.get(line, self.indent(line))

    def misplaced(self, rule: str) -> list[tuple[int, str]]:
        """(line, detail) for each expectation of this rule that the script does not meet."""
        found = []
        for e in self.expectations:
            got = self.leading(e.line)
            if rule == e.rule and "\t" not in got and got != " " * e.want:
                found.append(
                    (
                        e.line,
                        f"{e.what} should be indented {e.want} spaces, found {len(got)}",
                    )
                )
        return found

    # -- FMT-001 and FMT-002: bodies and closers
    # ---------------------------------------
    def _expect(
        self, rule: str, line: int, col: int, want: int, what: str
    ) -> None:
        if not self.first_on_line(line, col):
            return
        self.exp[line] = want
        if (
            rule != "FMT-004"
            and line > 1
            and BROKEN_CONTINUATION.search(self.lines[line - 2])
        ):
            rule = "FMT-004"  # the line before ends "\ ", so this line reads as its continuation
        self.expectations.append(Expectation(rule, line, want, what))

    def _body(self, statements, opener_line: int, what: str) -> None:
        for s in statements:
            self._expect(
                "FMT-001", s.line, s.col, self.expected(opener_line) + 2, what
            )

    def _closer(self, pos, opener_line: int, word: str) -> None:
        self._expect(
            "FMT-002", pos[0], pos[1], self.expected(opener_line), f"`{word}`"
        )

    @staticmethod
    def _opener(n) -> int:
        """The line an indented block hangs from: the brace or parenthesis of a function body is indented as the function itself."""
        if (
            n.kind in ("group", "subshell")
            and n.parent is not None
            and n.parent.kind == "function"
        ):
            return n.parent.line
        return n.line

    def _indentation(self) -> None:
        """FMT-001 and FMT-002: where every top-level command, and the body
        and closer of each block, branch, loop and case, should
        start."""
        for s in self.tree.script.body:
            self._expect("FMT-001", s.line, s.col, 0, "a top-level command")
        for n in self.tree.walk():
            self._indent_node(n)

    def _indent_node(self, n) -> None:
        """Where the body and closer of one block, branch, loop, case or array should start."""
        k = n.kind
        opener = self._opener(n)
        if k in ("group", "subshell"):
            self._body(n.body, opener, "a command in this block")
            self._closer(n.close, opener, "}" if k == "group" else ")")
        elif k == "if":
            self._indent_if(n, opener)
        elif k in ("while", "until", "for", "select"):
            self._body(n.body, opener, "a command in this loop")
            self._closer(n.close, opener, "done")
        elif k == "case":
            self._indent_case(n, opener)
        elif k == "simple":
            self._indent_arrays(n)

    def _indent_if(self, n: Node, opener: int) -> None:
        for b in n.branches:
            if b.kw == "elif":
                self._expect(
                    "FMT-002", b.line, b.col, self.expected(opener), "`elif`"
                )
            self._body(b.body, b.line, "a command in this branch")
        if n.else_body is not None:
            line, col = n.else_pos
            self._expect("FMT-002", line, col, self.expected(opener), "`else`")
            self._body(n.else_body, line, "a command in this branch")
        self._closer(n.close, opener, "fi")

    def _indent_case(self, n: Node, opener: int) -> None:
        for b in n.branches:
            self._expect(
                "FMT-001",
                b.line,
                b.col,
                self.expected(opener) + 2,
                "a case pattern",
            )
            self._body(b.body, b.line, "a command in this case branch")
            if b.term_pos is not None:
                self._expect(
                    "FMT-002",
                    b.term_pos[0],
                    b.term_pos[1],
                    self.expected(b.line) + 2,
                    f"`{b.terminator}`",
                )
        self._closer(n.close, opener, "esac")

    def _indent_arrays(self, n: Node) -> None:
        """The elements and the closing `)` of an array literal that spans lines."""
        for w in n.assigns + n.words_:
            for p in w.parts:
                if p.kind == "array" and p.end_line > p.line:
                    for e in p.inner:
                        self._expect(
                            "FMT-001",
                            e.line,
                            e.col,
                            self.expected(w.line) + 2,
                            "an array element",
                        )
                    self._expect(
                        "FMT-002",
                        p.end_line,
                        p.end_col,
                        self.expected(w.line),
                        "`)`",
                    )

    # -- FMT-004: continuation lines
    # ------------------------------------------------------------
    def anchor(self, node: Node) -> int:
        """The line a continuation of `node` is indented from."""
        while True:
            p = node.parent
            if p is not None and p.kind in ("andor", "pipeline"):
                items = chain_items(p)
                i = [x is node for x in items].index(True)
                if (
                    i > 0
                    and node.line > items[i - 1].end_line
                    and self.first_on_line(node.line, node.col)
                ):
                    return node.line
                node = p
                continue
            return node.line

    def _continuation_line(self, line: int, col: int, anchor: int) -> None:
        want = self.expected(anchor) + 2
        self.exp[line] = want
        self.expectations.append(
            Expectation("FMT-004", line, want, "a continuation line")
        )

    def _continuations(self) -> None:
        """FMT-004: where each continuation line should start, for and-or
        lists, pipelines, simple commands and `for` lists. An operator
        first on its line has its own rule."""
        for n in self.tree.walk():
            if n.kind in ("andor", "pipeline"):
                self._chain_continuations(n)
            elif n.kind == "simple":
                self._simple_continuations(n)
            elif n.kind in ("for", "select") and n.items:
                self._list_continuations(n)

    def _chain_continuations(self, n) -> None:
        """The items of an and-or list or a pipeline: an operator first on its line, or an item that starts a new line."""
        items = chain_items(n)
        for i in range(1, len(items)):
            op_line, op_col = n.op_pos[i - 1]
            if self.first_on_line(op_line, op_col):
                self._operator_first(n, op_line)
            elif items[i].line > items[i - 1].end_line:
                self._continuation_line(
                    items[i].line, items[i].col, self.anchor(n)
                )

    def _simple_continuations(self, n) -> None:
        """The words, assignments and redirections of a simple command that start a new line."""
        spans = [(w.line, w.col, end_line(w)) for w in n.assigns + n.words_]
        spans += [
            (
                r.line,
                r.col,
                end_line(r.target) if r.target is not None else r.line,
            )
            for r in n.redirs
        ]
        latest = None
        for line, col, end in sorted(spans):
            if latest is not None and line > latest:
                self._continuation_line(line, col, self.anchor(n))
            latest = end if latest is None else max(latest, end)

    def _list_continuations(self, n) -> None:
        """The words of a `for` or `select` list that start a new line."""
        latest = n.line
        for w in n.items:
            if w.line > latest:
                self._continuation_line(w.line, w.col, n.line)
            latest = max(latest, end_line(w))

    def _operator_first(self, chain: Node, op_line: int) -> None:
        """A line that starts with | && or ||. The formatter reports the
        end of the line before it, and the operator's own line too if
        that is misindented."""
        want = self.expected(self.anchor(chain)) + 2
        self.exp[op_line] = want
        if op_line - 1 not in self._operator_lines:
            before = self.lines[op_line - 2] if op_line >= 2 else ""
            content = before.rstrip(" \t").removesuffix("\\").rstrip(" \t")
            self.operator_events.append(
                (op_line - 1, len(content.encode("utf-8")) + 1)
            )
        got = self.leading(op_line)
        if "\t" not in got and got != " " * want:
            self.operator_events.append((op_line, 1))
        self.operator_events.append((op_line, len(got) + 1))
        self._operator_lines.add(op_line)
