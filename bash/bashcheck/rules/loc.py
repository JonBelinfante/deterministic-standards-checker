"""LOC: locale (LOC-001)."""
from __future__ import annotations

from ..config import Thresholds
from ..externals import external_commands
from ..header import header_of
from ..sources import SourceFile
from ..statements import words_of
from .base import Finding, Outcome, Rule

SORT_SENSITIVE = ("awk", "comm", "grep", "join", "sed", "sort", "uniq")


class Loc001(Rule):
    """An executable that runs a sort-order or character-range command pins `LC_COLLATE=C` after the `shopt` line."""

    id = "BSH-LOC-001"

    @staticmethod
    def _sort_sensitive_uses(tree) -> list:
        return [(n, name) for n, name, _ in external_commands(tree) if name in SORT_SENSITIVE]

    @staticmethod
    def _after_last_shopt(body: list):
        """The top-level statement straight after the last `shopt`, or None."""
        last_shopt = max((i for i, n in enumerate(body) if words_of(n)[:1] == ["shopt"]), default=None)
        return body[last_shopt + 1] if last_shopt is not None and last_shopt + 1 < len(body) else None

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """A script that runs a command whose output depends on sort order pins the locale: `export LC_COLLATE=C`
        is the statement straight after the last `shopt`. Libraries are exempt."""
        tree = source.outline
        if tree is None or header_of(source).kind == "library":
            return Outcome()
        uses = self._sort_sensitive_uses(tree)
        if not uses:
            return Outcome()
        following = self._after_last_shopt(tree.script.body)
        if following is not None and words_of(following) == ["export", "LC_COLLATE=C"]:
            return Outcome(True)
        node, name = uses[0]
        where = following or node
        return Outcome(True, [Finding(where.line, where.col, f"`{name}` depends on sort order; pin `export LC_COLLATE=C` straight after the `shopt` line")])
