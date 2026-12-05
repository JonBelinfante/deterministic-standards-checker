# python-kind: library
"""DOC: documentation (DOC-001)."""
from __future__ import annotations

__all__ = ["Doc001"]

from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile


class Doc001(TreeRule):
    """Every function has a comment line immediately before it.

    Every function is immediately preceded by at least one comment line.
    """

    rule_id = "BSH-DOC-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-DOC-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        comment_lines = {
            comment.line for comment in tree.comments if comment.own_line
        }
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "function":
                outcome.applicable = True
                if node.line - 1 not in comment_lines:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"`{node.name}` has no comment line "
                            "directly above it",
                        )
                    )
        return outcome
