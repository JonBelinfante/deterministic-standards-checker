# python-kind: library
"""HDC: here-documents (HDC-001 to HDC-005)."""
from __future__ import annotations

__all__ = [
    "FEEDS_A_SHELL",
    "GENERIC_DELIMITERS",
    "Hdc001",
    "Hdc002",
    "Hdc003",
    "Hdc004",
    "Hdc005",
    "UPPER_SNAKE",
    "heredocs",
]

import re
from typing import Iterator

from bashcheck.commands import SHELLS, effective_command
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Redirect
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile

_BODY_LINE = "body_line"
_END_LINE = "end_line"

GENERIC_DELIMITERS = (
    "EOF",
    "END",
    "EOT",
    "EOL",
    "TEXT",
    "DATA",
    "HEREDOC",
    "HERE",
    "DOC",
    "STOP",
    "MSG",
)
UPPER_SNAKE = re.compile(r"^(?!.*__)[A-Z][A-Z0-9_]*(?<!_)$")
FEEDS_A_SHELL = tuple(SHELLS) + ("ssh", "eval")


def heredocs(tree: Outline) -> Iterator[tuple[Node, Redirect]]:
    """Each here-document of the file with its statement.

    Args:
        tree: The parsed script.

    Yields:
        The (statement, redirection) pairs.
    """
    for node in tree.walk():
        for redirect in node.redirs:
            if redirect.heredoc is not None:
                yield node, redirect


class Hdc001(TreeRule):
    """The delimiter is quoted unless the body contains an expansion."""

    rule_id = "BSH-HDC-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-HDC-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for _, redirect in heredocs(tree):
            outcome.applicable = True
            if redirect.heredoc["quoted"]:
                continue
            expands = any(
                part.kind in ("param", "cmdsub", "arith", "backtick")
                for part in (redirect.heredoc["parts"] or [])
            )
            if not expands:
                outcome.findings.append(
                    Finding(
                        redirect.line,
                        redirect.col,
                        "the body has no expansion, so quote the "
                        "delimiter: `<<'NAME'`",
                    )
                )
        return outcome


class Hdc002(TreeRule):
    """No `<<-`; the body and closing delimiter start at column 1.

    No `<<-`; the body and the closing delimiter start at column 1.
    """

    rule_id = "BSH-HDC-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-HDC-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for _, redirect in heredocs(tree):
            outcome.applicable = True
            if redirect.heredoc["strip_tabs"] or redirect.op == "<<-":
                outcome.findings.append(
                    Finding(
                        redirect.line,
                        redirect.col,
                        "`<<-` indents the here-document; use "
                        "`<<` with the body at column 1",
                    )
                )
            elif not source.lines[redirect.heredoc[_END_LINE] - 1].startswith(
                redirect.heredoc["delimiter"]
            ):
                outcome.findings.append(
                    Finding(
                        redirect.heredoc[_END_LINE],
                        1,
                        "the closing delimiter starts at column 1",
                    )
                )
        return outcome


class Hdc003(TreeRule):
    """The delimiter is `UPPER_SNAKE_CASE` and names the content.

    The delimiter is `UPPER_SNAKE_CASE` and names the content, not
    `EOF`.
    """

    rule_id = "BSH-HDC-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-HDC-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for _, redirect in heredocs(tree):
            outcome.applicable = True
            name = redirect.heredoc["delimiter"]
            if name in GENERIC_DELIMITERS or not UPPER_SNAKE.match(name):
                outcome.findings.append(
                    Finding(
                        redirect.line,
                        redirect.col,
                        f"`{name}` is not an UPPER_SNAKE_CASE name "
                        "for the content (such as `USAGE`)",
                    )
                )
        return outcome


class Hdc004(TreeRule):
    """A here-document has at most `max_heredoc_lines` lines."""

    rule_id = "BSH-HDC-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-HDC-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for _, redirect in heredocs(tree):
            outcome.applicable = True
            lines = redirect.heredoc[_END_LINE] - redirect.heredoc[_BODY_LINE]
            if lines > config.constructs.max_heredoc_lines:
                outcome.findings.append(
                    Finding(
                        redirect.line,
                        redirect.col,
                        f"the here-document is {lines} lines; the "
                        f"limit is {config.constructs.max_heredoc_lines}",
                    )
                )
        return outcome


def _piped_to_a_shell(node: Node) -> bool:
    parent = node.parent
    if parent is None or parent.kind != "pipeline":
        return False
    later = parent.stages[
        [stage is node for stage in parent.stages].index(True) + 1 :
    ]
    return any(
        stage.kind == "simple" and effective_command(stage)[0] in FEEDS_A_SHELL
        for stage in later
    )


class Hdc005(TreeRule):
    """A here-document is never the input of a shell or remote shell."""

    rule_id = "BSH-HDC-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-HDC-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node, redirect in heredocs(tree):
            outcome.applicable = True
            if node.kind != "simple":
                continue
            if effective_command(node)[
                0
            ] in FEEDS_A_SHELL or _piped_to_a_shell(node):
                outcome.findings.append(
                    Finding(
                        redirect.line,
                        redirect.col,
                        "a here-document is run as a script here; "
                        "keep the text as data",
                    )
                )
        return outcome
