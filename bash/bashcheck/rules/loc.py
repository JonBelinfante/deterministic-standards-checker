# python-kind: library
"""LOC: locale (LOC-001)."""
from __future__ import annotations

__all__ = ["Loc001", "SORT_SENSITIVE"]

from bashcheck.config import Thresholds
from bashcheck.externals import external_commands
from bashcheck.header import header_of
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of

SORT_SENSITIVE = ("awk", "comm", "grep", "join", "sed", "sort", "uniq")


def _sort_sensitive_uses(tree: Outline) -> list[tuple[Node, str]]:
    return [
        (node, name)
        for node, name, _ in external_commands(tree)
        if name in SORT_SENSITIVE
    ]


def _after_last_shopt(body: list[Node]):
    """The top-level statement straight after the last `shopt`.

    Args:
        body: The top-level statements.

    Returns:
        The statement, or None.
    """
    last_shopt = max(
        (
            index
            for index, node in enumerate(body)
            if words_of(node)[:1] == ["shopt"]
        ),
        default=None,
    )
    return (
        body[last_shopt + 1]
        if last_shopt is not None and last_shopt + 1 < len(body)
        else None
    )


class Loc001(Rule):
    """An executable that depends on sort order pins the locale.

    A sort-order or character-range command needs `LC_COLLATE=C` pinned
    after the `shopt` line.
    """

    rule_id = "BSH-LOC-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the locale pin of an executable.

        A script that runs a command whose output depends on sort order
        pins the locale: `export LC_COLLATE=C` is the statement straight
        after the last `shopt`. Libraries are exempt.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or header_of(source).kind == "library":
            return Outcome()
        uses = _sort_sensitive_uses(tree)
        if not uses:
            return Outcome()
        following = _after_last_shopt(tree.script.body)
        if following is not None and words_of(following) == [
            "export",
            "LC_COLLATE=C",
        ]:
            return Outcome(True)
        node, name = uses[0]
        where = following or node
        return Outcome(
            True,
            [
                Finding(
                    where.line,
                    where.col,
                    f"`{name}` depends on sort order; pin `export "
                    "LC_COLLATE=C` straight after the `shopt` line",
                )
            ],
        )
