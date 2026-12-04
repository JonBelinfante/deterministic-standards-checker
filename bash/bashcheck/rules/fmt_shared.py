# python-kind: library
"""FMT: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = ["_SPACE", "_NeedsTree"]

from abc import abstractmethod

from bashcheck.config import Thresholds
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile


_SPACE = " "


class _NeedsTree(Rule):
    """A rule that works on the outline of a file that parses.

    A rule that works on the outline: not applicable to a file that does
    not parse.
    """

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge a file that parses, by `judge`.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found, or not applicable.
        """
        if source.outline is None:
            return Outcome()
        return Outcome(
            applicable=True,
            findings=sorted(
                self.judge(source, config),
                key=lambda finding: (finding.line, finding.column),
            ),
        )

    @abstractmethod
    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        """Find what breaks the rule in a file that parses.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            The findings.
        """
