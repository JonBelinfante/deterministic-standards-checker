# python-kind: library
"""Stand-ins for the orchestrator and verdict tests.

A small catalogue and rules that return what the test says.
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

from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.rules.base import Finding, Outcome, Rule
from dockerfilecheck.sources import SourceFile

TEST = "TEST"
NAME = "name"
ID = "id"
FIRST = "P1"


def entry(
    rule_id: str,
    stage: int = 1,
    principles: tuple[str, ...] = (FIRST,),
    targets: str = "any",
) -> dict[str, object]:
    """Make the catalogue entry of a fake rule.

    Args:
        rule_id: The full ID.
        stage: The reporting stage.
        principles: The principles it serves.
        targets: The target it applies to.

    Returns:
        The entry as it appears in rules.json.
    """
    return {
        ID: rule_id,
        "family": TEST,
        "table": TEST,
        "stage": stage,
        "principles": list(principles),
        "text": f"Text of {rule_id}.",
        "why": f"Why {rule_id}.",
        "fix": f"Fix {rule_id}.",
        "targets": targets,
    }


def catalogue(*entries: dict[str, object]) -> Catalogue:
    """Make a catalogue that holds some entries.

    Args:
        *entries: The entries.

    Returns:
        The catalogue.
    """
    data = {
        "standard": {NAME: "Test standard", "version": 1},
        "constitutionVersion": 1,
        "principles": [
            {ID: FIRST, NAME: "Fail predictably"},
            {ID: "P2", NAME: "Explicit over implicit"},
        ],
        "rules": list(entries),
    }
    return Catalogue(data)


class Fixed(Rule):
    """A rule that always returns the outcome it was given.

    Attributes:
        rule_id: The ID of the rule.
        outcome: What the rule returns.
        calls: The paths of the files it was run on.
    """

    def __init__(self, rule_id: str, outcome: Outcome | None) -> None:
        """Keep the outcome.

        Args:
            rule_id: The ID of the rule.
            outcome: What the rule returns.
        """
        self.rule_id = rule_id
        self.outcome = outcome
        self.calls: list[str] = []

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the file as this fake does.

        Args:
            source: The file.

        Returns:
            The outcome it was given.
        """
        self.calls.append(source.path)
        return self.outcome


class Raises(Rule):
    """A rule that has a defect.

    Attributes:
        rule_id: The ID of the rule.
    """

    def __init__(self, rule_id: str) -> None:
        """Keep the ID.

        Args:
            rule_id: The ID of the rule.
        """
        self.rule_id = rule_id

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the file as this fake does.

        Args:
            source: The file.

        Returns:
            Nothing: it always raises.
        """
        raise ValueError("a defect in the rule")


class FakeClock:
    """A clock that shows the time a test sets.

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
        """Read the clock.

        Returns:
            The time in nanoseconds.
        """
        return self.now


class Advances(Rule):
    """A rule that moves a fake clock on, to test the time limit.

    Attributes:
        rule_id: The ID of the rule.
        clock: The clock it moves.
        step: How far it moves the clock when it runs.
    """

    def __init__(self, rule_id: str, clock: FakeClock, step: int) -> None:
        """Keep the clock and the step.

        Args:
            rule_id: The ID of the rule.
            clock: The clock to move.
            step: How far to move it.
        """
        self.rule_id = rule_id
        self.clock = clock
        self.step = step

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the file as this fake does.

        Args:
            source: The file.

        Returns:
            An outcome that applies, with no finding.
        """
        self.clock.now += self.step
        return Outcome(True)


def finding(line: int, column: int, detail: str) -> Finding:
    """Make a finding.

    Args:
        line: The line.
        column: The column.
        detail: What is wrong.

    Returns:
        The finding.
    """
    return Finding(line, column, detail)
