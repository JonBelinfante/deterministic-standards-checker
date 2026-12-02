# python-kind: test
"""Stand-ins for the orchestrator and verdict tests: a small catalogue and rules that return what the test says."""

from __future__ import annotations

from composecheck.catalogue import Catalogue
from composecheck.rules.base import Outcome, Rule


def entry(rule_id, stage=1, principles=("P1",)):
    return {
        "id": rule_id,
        "family": "TEST",
        "table": "TEST",
        "stage": stage,
        "principles": list(principles),
        "text": f"Text of {rule_id}.",
        "why": f"Why {rule_id}.",
        "fix": f"Fix {rule_id}.",
        "profile": "F",
        "tiers": "all",
    }


def catalogue(*entries):
    data = {
        "standard": {"name": "Test standard", "version": 1},
        "constitutionVersion": 1,
        "principles":
            [
                {"id": "P1", "name": "Fail predictably"},
                {"id": "P2", "name": "Explicit over implicit"}
            ],
        "rules": list(entries),
    }
    return Catalogue(data)


class Fixed(Rule):
    """A rule that always returns the outcome it was given."""

    def __init__(self, rule_id, outcome):
        self.id = rule_id
        self._outcome = outcome
        self.calls = []

    def check(self, source):
        self.calls.append(source.path)
        return self._outcome


class Raises(Rule):
    def __init__(self, rule_id):
        self.id = rule_id

    def check(self, source):
        raise ValueError("a defect in the rule")


class Advances(Rule):
    """A rule that moves a fake clock forward when it runs, to test the time limit."""

    def __init__(self, rule_id, clock, step):
        self.id = rule_id
        self._clock = clock
        self._step = step

    def check(self, source):
        self._clock.now += self._step
        return Outcome(True)


class FakeClock:
    def __init__(self, now=0):
        self.now = now

    def __call__(self):
        return self.now


def finding(line, column, detail):
    from composecheck.rules.base import Finding

    return Finding(line, column, detail)
