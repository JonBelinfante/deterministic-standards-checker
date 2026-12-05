# python-kind: library
"""Where each line of a script belongs.

This is the shared model behind FMT-001, 002, 004 and 005. They all ask
the same question: is this line indented as the standard says? The
answer comes from the shape of the script, so it is worked out once,
here, and each rule judges its own part of it.

Every line is measured against where it *should* be (the expected indent
of its opener), not where the opener happens to be. One misplaced opener
is therefore one finding for the opener, plus one for each line it drags
out of place, which is also what the formatter reports.

A line indented with a tab is left to LAY-001, so it is never judged
here.
"""
from __future__ import annotations

__all__ = [
    "BROKEN_CONTINUATION",
    "Expectation",
    "IndentPlan",
    "chain_items",
    "end_line",
]

from dataclasses import dataclass
import re

from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part, Word

BROKEN_CONTINUATION = re.compile(
    r"\\[ \t]+$"
)  # a backslash, then spaces, then the end of the line


_BODY = "FMT-001"
_CLOSER = "FMT-002"
_CONTINUED = "FMT-004"
_CHAINS = ("andor", "pipeline")
_GROUP = "group"
_SPACE = " "
_TAB = "\t"
_BLANKS = " \t"


@dataclass(frozen=True)
class Expectation:
    """A line that starts something, and how far in it should be."""

    rule: str  # FMT-001, FMT-002 or FMT-004
    line: int
    want: int  # spaces
    what: str  # "a command in this block"


def chain_items(node: Node) -> list[Node]:
    """Give the items of an and-or list or a pipeline.

    Args:
        node: The node.

    Returns:
        The items.
    """
    return node.items if node.kind == "andor" else node.stages


def end_line(word: Word) -> int:
    """Find the line on which a word ends.

    Args:
        word: The word.

    Returns:
        The number of the line.
    """
    return word.line + word.text.count("\n")


def _opener(node: Node) -> int:
    """Find the line that an indented block hangs from.

    The brace or parenthesis of a function body is indented as the
    function itself.

    Args:
        node: The node.

    Returns:
        The number of the line.
    """
    if (
        node.kind in (_GROUP, "subshell")
        and node.parent is not None
        and node.parent.kind == "function"
    ):
        return node.parent.line
    return node.line


class IndentPlan:
    """The indent that each line of a script should have.

    Attributes:
        tree: The outline of the file.
        lines: The lines of the file.
        exp: The indent each checked line should have.
        expectations: What each line that starts something should meet.
        operator_events: Positions where an operator starts a line, in
            the order the formatter finds them (FMT-004).
    """

    def __init__(self, tree: Outline, lines: list[str]) -> None:
        """Work out the plan for a script.

        Args:
            tree: The outline of the file.
            lines: The lines of the file.
        """
        self.tree = tree
        self.lines = lines
        self.exp: dict[int, int] = {}  # line -> indent it should have
        self.expectations: list[Expectation] = []
        # Positions where an operator starts a line, in the order the
        # formatter finds them (FMT-004).
        self.operator_events: list[tuple[int, int]] = []
        _Indentation(self).add_all()
        _Continuations(self).add_all()

    # -- facts about physical lines
    def indent(self, line: int) -> int:
        """Count the spaces that start a line.

        Args:
            line: The number of the line, counted from 1.

        Returns:
            The number of spaces.
        """
        text = self.lines[line - 1]
        return len(text) - len(text.lstrip(_SPACE))

    def leading(self, line: int) -> str:
        """Give the spaces and tabs that start a line.

        Args:
            line: The number of the line, counted from 1.

        Returns:
            The text.
        """
        text = self.lines[line - 1]
        return text[: len(text) - len(text.lstrip(_BLANKS))]

    def first_on_line(self, line: int, col: int) -> bool:
        """Say whether only spaces come before a column.

        Args:
            line: The number of the line, counted from 1.
            col: The column, counted from 1.

        Returns:
            True if they do.
        """
        return self.lines[line - 1][: col - 1].strip() == ""

    def expected(self, line: int) -> int:
        """Say where a line belongs.

        Args:
            line: The number of the line, counted from 1.

        Returns:
            Its checked position, else where it is.
        """
        return self.exp.get(line, self.indent(line))

    def misplaced(self, rule: str) -> list[tuple[int, str]]:
        """Find the unmet expectations of a rule.

        Args:
            rule: The ID of the rule.

        Returns:
            (line, detail) for each.
        """
        found = []
        for expectation in self.expectations:
            got = self.leading(expectation.line)
            if (
                rule == expectation.rule
                and _TAB not in got
                and got != _SPACE * expectation.want
            ):
                found.append(
                    (
                        expectation.line,
                        f"{expectation.what} should be indented "
                        f"{expectation.want} spaces, found {len(got)}",
                    )
                )
        return found

    # -- FMT-001 and FMT-002: bodies and closers

    # -- FMT-004: continuation lines
    def anchor(self, node: Node) -> int:
        """Find the line a continuation of a node is indented from.

        Args:
            node: The node.

        Returns:
            The number of the line.
        """
        while node.parent is not None and node.parent.kind in _CHAINS:
            items = chain_items(node.parent)
            position = [item is node for item in items].index(True)
            if (
                position > 0
                and node.line > items[position - 1].end_line
                and self.first_on_line(node.line, node.col)
            ):
                break
            node = node.parent
        return node.line


class _Indentation:
    """The planning of the block indents of one `IndentPlan`.

    Attributes:
        plan: The plan that is filled in.
    """

    def __init__(self, plan: IndentPlan) -> None:
        self.plan = plan

    def _expect(
        self, rule: str, line: int, col: int, want: int, what: str
    ) -> None:
        if not self.plan.first_on_line(line, col):
            return
        self.plan.exp[line] = want
        if (
            rule != _CONTINUED
            and line > 1
            and BROKEN_CONTINUATION.search(self.plan.lines[line - 2])
        ):
            # The line before ends "\ ", so this one reads as its
            # continuation.
            rule = _CONTINUED
        self.plan.expectations.append(Expectation(rule, line, want, what))

    def _body(self, statements, opener_line: int, what: str) -> None:
        for statement in statements:
            self._expect(
                _BODY,
                statement.line,
                statement.col,
                self.plan.expected(opener_line) + 2,
                what,
            )

    def _closer(self, pos, opener_line: int, word: str) -> None:
        self._expect(
            _CLOSER,
            pos[0],
            pos[1],
            self.plan.expected(opener_line),
            f"`{word}`",
        )

    def add_all(self) -> None:
        """Plan the indent of commands, bodies and closers.

        These are FMT-001 and FMT-002: every top-level command, and the
        body and closer of each block, branch, loop and case.
        """
        for statement in self.plan.tree.script.body:
            self._expect(
                _BODY, statement.line, statement.col, 0, "a top-level command"
            )
        for node in self.plan.tree.walk():
            self._indent_node(node)

    def _indent_node(self, node) -> None:
        """Plan the body and closer of one compound command or array.

        Args:
            node: The node.
        """
        kind = node.kind
        opener = _opener(node)
        if kind in (_GROUP, "subshell"):
            self._body(node.body, opener, "a command in this block")
            self._closer(node.close, opener, "}" if kind == _GROUP else ")")
        elif kind == "if":
            self._indent_if(node, opener)
        elif kind in ("while", "until", "for", "select"):
            self._body(node.body, opener, "a command in this loop")
            self._closer(node.close, opener, "done")
        elif kind == "case":
            self._indent_case(node, opener)
        elif kind == "simple":
            self._indent_arrays(node)

    def _indent_if(self, node: Node, opener: int) -> None:
        for branch in node.branches:
            if branch.kw == "elif":
                self._expect(
                    _CLOSER,
                    branch.line,
                    branch.col,
                    self.plan.expected(opener),
                    "`elif`",
                )
            self._body(branch.body, branch.line, "a command in this branch")
        if node.else_body is not None:
            line, col = node.else_pos
            self._expect(
                _CLOSER, line, col, self.plan.expected(opener), "`else`"
            )
            self._body(node.else_body, line, "a command in this branch")
        self._closer(node.close, opener, "fi")

    def _indent_case(self, node: Node, opener: int) -> None:
        for branch in node.branches:
            self._expect(
                _BODY,
                branch.line,
                branch.col,
                self.plan.expected(opener) + 2,
                "a case pattern",
            )
            self._body(
                branch.body, branch.line, "a command in this case branch"
            )
            if branch.term_pos is not None:
                self._expect(
                    _CLOSER,
                    branch.term_pos[0],
                    branch.term_pos[1],
                    self.plan.expected(branch.line) + 2,
                    f"`{branch.terminator}`",
                )
        self._closer(node.close, opener, "esac")

    def _indent_arrays(self, node: Node) -> None:
        """Plan the array literals of a command that span lines.

        Args:
            node: The node.
        """
        for word in node.assigns + node.words_:
            for part in word.parts:
                if part.kind == "array" and part.last.line > part.line:
                    self._indent_array(word, part)

    def _indent_array(self, word: Word, part: Part) -> None:
        for element in part.inner:
            self._expect(
                _BODY,
                element.line,
                element.col,
                self.plan.expected(word.line) + 2,
                "an array element",
            )
        self._expect(
            _CLOSER,
            part.last.line,
            part.last.col,
            self.plan.expected(word.line),
            "`)`",
        )


class _Continuations:
    """The planning of the continuation lines of one `IndentPlan`.

    Attributes:
        plan: The plan that is filled in.
    """

    def __init__(self, plan: IndentPlan) -> None:
        self.plan = plan
        self._operator_lines = set()

    def _continuation_line(self, line: int, col: int, anchor: int) -> None:
        want = self.plan.expected(anchor) + 2
        self.plan.exp[line] = want
        self.plan.expectations.append(
            Expectation(_CONTINUED, line, want, "a continuation line")
        )

    def add_all(self) -> None:
        """Plan the continuation lines (FMT-004).

        They are those of and-or lists, pipelines, simple commands and
        `for` lists. An operator first on its line has its own rule.
        """
        for node in self.plan.tree.walk():
            if node.kind in _CHAINS:
                self._chain_continuations(node)
            elif node.kind == "simple":
                self._simple_continuations(node)
            elif node.kind in ("for", "select") and node.items:
                self._list_continuations(node)

    def _chain_continuations(self, node) -> None:
        """Plan the lines of an and-or list or a pipeline.

        A line starts with an operator, or an item starts a new line.

        Args:
            node: The node.
        """
        items = chain_items(node)
        for index in range(1, len(items)):
            op_line, op_col = node.op_pos[index - 1]
            if self.plan.first_on_line(op_line, op_col):
                self._operator_first(node, op_line)
            elif items[index].line > items[index - 1].end_line:
                self._continuation_line(
                    items[index].line, items[index].col, self.plan.anchor(node)
                )

    def _simple_continuations(self, node) -> None:
        """Plan the lines that continue a simple command.

        Args:
            node: The node.
        """
        spans = [
            (word.line, word.col, end_line(word))
            for word in node.assigns + node.words_
        ]
        spans += [
            (redirect.line, redirect.col, end_line(redirect.target))
            for redirect in node.redirs
        ]
        latest = None
        for line, col, end in sorted(spans):
            if latest is not None and line > latest:
                self._continuation_line(line, col, self.plan.anchor(node))
            latest = end if latest is None else max(latest, end)

    def _list_continuations(self, node) -> None:
        """Plan the lines that continue a `for` or `select` list.

        Args:
            node: The node.
        """
        latest = node.line
        for word in node.items:
            if word.line > latest:
                self._continuation_line(word.line, word.col, node.line)
            latest = max(latest, end_line(word))

    def _operator_first(self, chain: Node, op_line: int) -> None:
        """Plan a line that starts with `|`, `&&` or `||`.

        The formatter reports the end of the line before it, and the
        operator's own line too if that is misindented.

        Args:
            chain: The and-or list or pipeline.
            op_line: The line that starts with the operator.
        """
        want = self.plan.expected(self.plan.anchor(chain)) + 2
        self.plan.exp[op_line] = want
        if op_line - 1 not in self._operator_lines:
            before = self.plan.lines[op_line - 2] if op_line >= 2 else ""
            content = before.rstrip(_BLANKS).removesuffix("\\").rstrip(_BLANKS)
            self.plan.operator_events.append(
                (op_line - 1, len(content.encode("utf-8")) + 1)
            )
        got = self.plan.leading(op_line)
        if _TAB not in got and got != _SPACE * want:
            self.plan.operator_events.append((op_line, 1))
        self.plan.operator_events.append((op_line, len(got) + 1))
        self._operator_lines.add(op_line)
