# python-kind: library
"""Stand-ins for the orchestrator and verdict tests.

They are a small catalogue and rules that return what the test says.
"""

from __future__ import annotations

__all__ = [
    "Advances",
    "FakeClock",
    "Fixed",
    "Raises",
    "catalogue",
    "entry",
    "finding",
]

from collections.abc import Sequence

from composecheck.catalogue import Catalogue
from composecheck.rules.base import Finding, Outcome, Rule
from composecheck.sources import SourceFile

FAMILY = "TEST"
NAME = "name"
ID = "id"


def entry(
    rule_id: str, stage: int = 1, principles: Sequence[str] = ("P1",)
) -> dict[str, object]:
    """Make the data of one rule.

    Args:
        rule_id: The full ID.
        stage: The reporting stage.
        principles: The principles it serves.

    Returns:
        An entry as rules.json holds it.
    """
    return {
        ID: rule_id,
        "family": FAMILY,
        "table": FAMILY,
        "stage": stage,
        "principles": list(principles),
        "text": f"Text of {rule_id}.",
        "why": f"Why {rule_id}.",
        "fix": f"Fix {rule_id}.",
        "profile": "F",
        "tiers": "all",
    }


def catalogue(*entries: dict[str, object]) -> Catalogue:
    """Make a catalogue of the given rules.

    Args:
        *entries: The data of the rules.

    Returns:
        The catalogue.
    """
    data = {
        "standard": {NAME: "Test standard", "version": 1},
        "constitutionVersion": 1,
        "principles": [
            {ID: "P1", NAME: "Fail predictably"},
            {ID: "P2", NAME: "Explicit over implicit"},
        ],
        "rules": list(entries),
    }
    return Catalogue(data)


class Fixed(Rule):
    """A rule that always returns the outcome it was given.

    Attributes:
        rule_id: The full ID.
        calls: The paths of the files it was given.
    """

    def __init__(self, rule_id: str, outcome: object) -> None:
        """Keep the outcome.

        Args:
            rule_id: The full ID.
            outcome: What every check returns.
        """
        self.rule_id = rule_id
        self._outcome = outcome
        self.calls: list[str] = []

    def check_source(self, source: SourceFile) -> object:
        """Record the file and give the outcome.

        Args:
            source: The file.

        Returns:
            The outcome it was given.
        """
        self.calls.append(source.path)
        return self._outcome


class Raises(Rule):
    """A rule with a defect.

    Attributes:
        rule_id: The full ID.
    """

    def __init__(self, rule_id: str) -> None:
        """Keep the ID.

        Args:
            rule_id: The full ID.
        """
        self.rule_id = rule_id

    def check_source(self, source: SourceFile) -> Outcome:
        """Fail.

        Args:
            source: The file.

        Raises:
            ValueError: Always.
        """
        raise ValueError("a defect in the rule")


class Advances(Rule):
    """A rule that moves a fake clock forward when it runs.

    Attributes:
        rule_id: The full ID.
    """

    def __init__(self, rule_id: str, clock: FakeClock, step: int) -> None:
        """Keep the clock and the step.

        Args:
            rule_id: The full ID.
            clock: The clock to move.
            step: How far each run moves it, in nanoseconds.
        """
        self.rule_id = rule_id
        self._clock = clock
        self._step = step

    def check_source(self, source: SourceFile) -> Outcome:
        """Move the clock.

        Args:
            source: The file.

        Returns:
            An outcome with no finding.
        """
        self._clock.now += self._step
        return Outcome(True)


class FakeClock:
    """A clock that moves only when it is told to.

    Attributes:
        now: The time in nanoseconds.
    """

    def __init__(self, now: int = 0) -> None:
        """Set the time.

        Args:
            now: The time in nanoseconds.
        """
        self.now = now

    def __call__(self) -> int:
        """Read the time.

        Returns:
            The time in nanoseconds.
        """
        return self.now


def finding(line: int, column: int, detail: str) -> Finding:
    """Make a finding.

    Args:
        line: The line.
        column: The column.
        detail: The words.

    Returns:
        The finding.
    """
    return Finding(line, column, detail)
