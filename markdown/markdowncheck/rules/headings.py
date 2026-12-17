# python-kind: library
"""The HEAD rules: the title and the outline of the headings.

A heading is ATX or setext, wherever it is, block quotes and list items
included. The headings, their order and their parents come from
`markdowncheck.outline`. A rule that compares headings reports the later
one.
"""

__all__ = [
    "Head001",
    "Head002",
    "Head003",
    "Head004",
    "RULES",
]

import itertools
from typing import override

from markdowncheck.outline import outline as outline_of
from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.syntax import tree


def _is_title(node: tree.Node) -> bool:
    return isinstance(node, tree.Heading) and node.level == 1


class Head001(base.TreeRule):
    """MKD-HEAD-001: the first block is a level-1 heading."""

    rule_id = "MKD-HEAD-001"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        if not document.children:
            finding = base.Finding(1, 1, "the file has no title")
            return base.Outcome(True, (finding,))
        # A block quote or a list is the first block itself, whatever
        # heading it holds (C11).
        first = document.children[0]
        faults = [] if _is_title(first) else [first]
        return base.report(faults, "the first block is not a level-1 heading")


class Head002(base.TreeRule):
    """MKD-HEAD-002: the file has at most one level-1 heading."""

    rule_id = "MKD-HEAD-002"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        entries = outline_of(document)
        if not entries:
            return base.Outcome()
        titles = [
            entry.heading for entry in entries if _is_title(entry.heading)
        ]
        return base.report(titles[1:], "a level-1 heading after the first")


class Head003(base.TreeRule):
    """MKD-HEAD-003: no heading skips a level on the way down."""

    rule_id = "MKD-HEAD-003"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        found = [entry.heading for entry in outline_of(document)]
        if len(found) < 2:
            return base.Outcome()
        faults = [
            heading
            for before, heading in itertools.pairwise(found)
            if heading.level > before.level + 1
        ]
        return base.report(
            faults, "a heading more than one level deeper than the one before"
        )


class Head004(base.TreeRule):
    """MKD-HEAD-004: sibling headings differ in their text."""

    rule_id = "MKD-HEAD-004"

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        entries = outline_of(document)
        if not entries:
            return base.Outcome()
        seen: set[tuple[int | None, int, str]] = set()
        repeats = []
        for entry in entries:
            key = (entry.parent, entry.heading.level, entry.heading.text)
            if key in seen:
                repeats.append(entry.heading)
            seen.add(key)
        return base.report(
            repeats, "a heading with the text of an earlier sibling heading"
        )


RULES: tuple[type[base.Rule], ...] = (
    Head001,
    Head002,
    Head003,
    Head004,
)
