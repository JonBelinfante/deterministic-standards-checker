"""DOC: documentation (DOC-001)."""
from __future__ import annotations

from ..config import Thresholds
from ..outline import Outline
from ..sources import SourceFile
from .base import Finding, Outcome, Rule, TreeRule


class Doc001(TreeRule):
    """Every function is immediately preceded by at least one comment line."""

    id = "BSH-DOC-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        comment_lines = {c.line for c in tree.comments if c.own_line}
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "function":
                outcome.applicable = True
                if node.line - 1 not in comment_lines:
                    outcome.findings.append(Finding(node.line, node.col, f"`{node.name}` has no comment line directly above it"))
        return outcome
