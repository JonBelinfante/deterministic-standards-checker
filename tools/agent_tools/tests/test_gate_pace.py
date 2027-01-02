# python-kind: test
"""Tests of the seconds, the slowdown note and the slowest classes."""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import events, gate_pace
from tools.agent_tools.tests import test_gate

LINE = "[{n}/9] tests.test_{name}: {count} tests, {seconds}s, started x"


def _ended(root: Path, seconds: float, *, ok: bool = True,
           name: str = "branch", folder: str = "java") -> None:
    events.log(root, "gate", "end", gate=name, folder=folder,
               seconds=seconds, ok=ok)


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop(events.OFF, None)


class TheUsualTime(_Case):
    """The median of the earlier passing runs."""

    def test_too_few_runs_give_no_usual_time(self):
        for seconds in (100.0, 110.0):
            _ended(self.root, seconds)
        self.assertEqual(gate_pace.usual(self.root, "branch", "java"), 0.0)

    def test_the_median_of_passing_runs_of_this_gate_and_flavour(self):
        for seconds in (100.0, 120.0, 140.0):
            _ended(self.root, seconds)
        _ended(self.root, 900.0, ok=False)
        _ended(self.root, 900.0, folder="bash")
        _ended(self.root, 900.0, name="test")
        self.assertEqual(gate_pace.usual(self.root, "branch", "java"), 120.0)


class TheNote(unittest.TestCase):
    """When a run is called slow."""

    def test_a_slow_run_is_named(self):
        self.assertIn("2.0 times", gate_pace.note(200.0, 100.0))

    def test_a_run_within_the_factor_is_not(self):
        self.assertEqual(gate_pace.note(150.0, 100.0), "")

    def test_no_usual_time_gives_no_note(self):
        self.assertEqual(gate_pace.note(500.0, 0.0), "")


class TheSlowestClasses(unittest.TestCase):
    """What the coverage tool printed."""

    def test_the_longest_come_first_and_only_ten_are_kept(self):
        lines = [LINE.format(n=count, name=f"a{count:02}", count=count,
                           seconds=count)
                 for count in range(1, 13)]
        found = gate_pace.slowest("\n".join(lines) + "\nother line\n")
        self.assertEqual(len(found), gate_pace.SLOWEST)
        self.assertEqual(found[0]["class"], "tests.test_a12")
        self.assertEqual(found[0]["seconds"], 12.0)
        self.assertEqual(found[0]["tests"], 12)

    def test_no_classes_give_an_empty_list(self):
        self.assertEqual(gate_pace.slowest("nothing"), [])


class InAGate(test_gate.Fixture):
    """The gate result carries the seconds and the note."""

    def _result(self, median: float) -> dict[str, object]:
        self.replies = [(0, test_gate.PASSING)]
        with mock.patch.object(gate_pace, "usual", return_value=median):
            return self._call("test")[1]["gates"][0]

    def test_the_result_has_its_seconds(self):
        result = self._result(0.0)
        self.assertIn("seconds", result)
        self.assertNotIn("slower_than_usual", result)

    def test_a_slow_run_is_said_to_be_slow(self):
        self.assertIn("slower_than_usual", self._result(1e-9))

    def test_the_branch_gate_lists_its_slowest_classes(self):
        self.replies = [(0, "[1/1] tests.test_x: 3 tests, 2.5s, s\n"
                         + test_gate.COVERED)]
        result = self._call("branch")[1]["gates"][0]
        self.assertEqual(result["slowest_classes"][0]["seconds"], 2.5)
