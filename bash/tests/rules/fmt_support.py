# python-kind: library
"""FMT: what the test modules of the family share."""
from __future__ import annotations

__all__ = [
    "FMT",
    "found",
    "where",
    "F1",
    "F2",
]

from bashcheck.rules.fmt import Fmt001, Fmt002, Fmt003, Fmt004, Fmt005
from bashcheck.rules.fmt_spacing import Fmt006, Fmt007, Fmt008
from tests.helpers import run_rules, where as rule_where


FMT = {
    f"FMT-00{index}": rule_class
    for index, rule_class in enumerate(
        [Fmt001, Fmt002, Fmt003, Fmt004, Fmt005, Fmt006, Fmt007, Fmt008], 1
    )
}


def found(
    text: str, rules: tuple[str, ...] = ("FMT-001", "FMT-002")
) -> list[tuple[str, int]]:
    """Return what the given rules find in the text.

    Args:
        text: The script text.
        rules: The identifiers of the rules to run.

    Returns:
        A (rule, line) pair for each finding.
    """
    return [
        (finding.rule, finding.line)
        for finding in run_rules([FMT[rule_name] for rule_name in rules], text)
    ]


def where(text: str, rule: str) -> list[tuple[int, int]]:
    """Return where one rule reports in the text.

    Args:
        text: The script text.
        rule: The rule identifier.

    Returns:
        The (line, column) of each finding.
    """
    return rule_where(FMT[rule], text)


F1 = "FMT-001"
F2 = "FMT-002"
