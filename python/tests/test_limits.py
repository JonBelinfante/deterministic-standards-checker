# python-kind: test
"""Limits (A-5; PRD AC4): the limits of the checker, end to end.

A file within a limit is judged. A file past one fails STRUCT-001 at the
token that passes it, the same on every interpreter. The time limit
gives exit 3 and no verdict, tested with a clock that the test sets.
"""

import io
import itertools
import json
from pathlib import Path
import tempfile
import unittest

from pythoncheck import cli
from pythoncheck.syntax import tree

HEAD = "# python-kind: library\n"
SECOND = 1_000_000_000


def _check(text: str, clock=None) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "a.py").write_text(text, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", folder, "--format", "json", "a.py"]
        code = cli.main(argv, clock=clock, out=out, err=err)
    return code, out.getvalue(), err.getvalue()


def _positions(text: str, rule: str) -> list[tuple[int, int]]:
    out = _check(text)[1]
    found = json.loads(out)["files"][0]["findings"]
    return [(item["location"]["line"], item["location"]["column"])
            for item in found if item["rule"] == rule]


def _nested(depth: int) -> str:
    return HEAD + "VALUE = " + "[" * depth + "]" * depth + "\n"


class TheLimits(unittest.TestCase):
    def test_the_limits_are_the_documented_ones(self):
        self.assertEqual(tree.LIMITS["bracket depth"], 100)
        self.assertEqual(tree.LIMITS["integer digits"], 4000)

    def test_brackets_at_the_limit_are_judged(self):
        self.assertEqual(_positions(_nested(100), "PYT-STRUCT-001"), [])

    def test_brackets_past_the_limit_fail_at_the_first_one_too_deep(self):
        self.assertEqual(_positions(_nested(101), "PYT-STRUCT-001"),
                         [(2, 109)])

    def test_a_large_integer_at_the_limit_is_judged(self):
        text = HEAD + "VALUE = " + "9" * 4000 + "\n"
        self.assertEqual(_positions(text, "PYT-STRUCT-001"), [])

    def test_a_large_integer_past_the_limit_fails(self):
        text = HEAD + "VALUE = " + "9" * 4001 + "\n"
        self.assertEqual(_positions(text, "PYT-STRUCT-001"), [(2, 9)])

    def test_indentation_past_the_limit_fails(self):
        lines = [f"{'    ' * depth}if VALUE:" for depth in range(52)]
        text = HEAD + "\n".join(lines) + "\n" + "    " * 52 + "pass\n"
        self.assertEqual(_positions(text, "PYT-STRUCT-001"), [(53, 1)])

    def test_a_long_file_is_judged_and_not_refused(self):
        lines = [f"VALUE_{number} = {number}\n" for number in range(3000)]
        text = HEAD + "".join(lines)
        self.assertIn(_check(text)[0], (0, 1))


class TheTimeLimit(unittest.TestCase):
    def test_a_file_that_takes_too_long_gives_exit_3_and_no_verdict(self):
        ticks = itertools.chain([0], itertools.repeat(6 * SECOND))
        code, out, err = _check(HEAD, clock=lambda: next(ticks))
        self.assertEqual((code, out), (3, ""))
        self.assertIn("time limit of 5 seconds", err)

    def test_a_file_within_the_limit_is_judged(self):
        code, out, _ = _check(HEAD, clock=lambda: 0)
        self.assertEqual(code, 1)
        self.assertTrue(out)
