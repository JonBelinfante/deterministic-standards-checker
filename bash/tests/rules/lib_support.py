# python-kind: library
"""LIB: what the test modules of the family share."""
from __future__ import annotations

__all__ = [
    "seen",
]

from bashcheck.config import Thresholds
from bashcheck.rules.base import Rule
from tests.helpers import run_rule, source


def seen(
    rule: type[Rule], text: str, path: str | None = None
) -> tuple[bool, list[tuple[int, int]]]:
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.
        path: The file name to judge it under.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = (
        run_rule(rule, text)
        if path is None
        else rule().check(source(text, path), Thresholds())
    )
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]
