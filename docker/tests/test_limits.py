# python-kind: test
"""Limits (P8-3; design 8a).

Command substitution nests at most 64 levels, deep or large input gives
a verdict and never a traceback, and the per-file time limit stops a run
with exit 3. A controlled clock is used, so the tests never depend on
real time.
"""
import io
from pathlib import Path
import tempfile
import unittest

from dockerfilecheck import cli
from dockerfilecheck.deadline import LIMIT_NANOSECONDS
from dockerfilecheck.exits import EXIT_DID_NOT_RUN, EXIT_DOES_NOT_CONFORM
from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.parser import parse
from tests.fakes import FakeClock

HEAD = "FROM python:3.12.4-slim-bookworm\n"


def _nested(levels):
    return (
        HEAD
        + "RUN echo "
        + "$(echo " * levels
        + "x"
        + ")" * levels
        + "\nUSER app\n"
    )


class TheNestingLimit(unittest.TestCase):
    def test_64_levels_parse_and_65_are_an_error_at_the_opening(self):
        self.assertTrue(parse(_nested(64)).stages)
        with self.assertRaises(ParseError) as caught:
            parse(_nested(65))
        self.assertEqual(caught.exception.line, 2)

    def test_a_very_deep_nesting_is_a_parse_error_not_a_crash(self):
        with self.assertRaises(ParseError):
            parse(_nested(5000))
        # backticks pair up; they do not nest
        self.assertTrue(parse(HEAD + "RUN echo " + "`" * 5000 + "\n").stages)

    def test_the_command_line_fails_struct_001_for_it(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.Dockerfile").write_text(
                _nested(65), encoding="utf-8"
            )
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                ["check", "--root", folder, "a.Dockerfile"], out=out, err=err
            )
        self.assertEqual(code, EXIT_DOES_NOT_CONFORM)
        self.assertIn("DKF-STRUCT-001", out.getvalue())
        self.assertEqual(err.getvalue(), "")


class TheSizeOfInput(unittest.TestCase):
    """The clock is fixed, so no run reaches the real limit.

    The clock is fixed, so a slow machine (or a tracer) cannot reach the
    real 5-second limit and fail the test.
    """

    def check(self, text):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.Dockerfile").write_text(text, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                ["check", "--root", folder, "a.Dockerfile"],
                out=out,
                err=err,
                clock=lambda: 0,
            )
        return code, out.getvalue(), err.getvalue()

    def test_a_file_of_many_instructions_gets_a_verdict(self):
        code, out, err = self.check(HEAD + "ENV A=1\n" * 3000 + "USER app\n")
        self.assertEqual(code, 0, out + err)

    def test_one_very_long_line_gets_a_verdict(self):
        code, out, err = self.check(
            HEAD + "RUN echo " + "x" * 200_000 + "\nUSER app\n"
        )
        self.assertEqual(code, 0, out + err)

    def test_a_long_continued_instruction_gets_a_verdict(self):
        code, _, err = self.check(
            HEAD + "RUN echo a" + " \\\n  b" * 3000 + "\nUSER app\n"
        )
        self.assertEqual(err, "")
        self.assertIn(code, (0, 1))

    def test_many_stages_get_a_verdict(self):
        err = self.check(
            "".join(
                f"FROM python:3.12.4-slim-bookworm AS s{i}\nUSER app\n"
                for i in range(300)
            )
        )[2]
        self.assertEqual(err, "")


class TheTimeLimit(unittest.TestCase):
    def run_with(self, ticks):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.Dockerfile").write_text(
                HEAD + "USER app\n", encoding="utf-8"
            )
            out, err = io.StringIO(), io.StringIO()
            clock = FakeClock()
            counter = iter(ticks)

            def tick():
                clock.now = next(counter, clock.now)
                return clock.now

            code = cli.main(
                ["check", "--root", folder, "a.Dockerfile"],
                out=out,
                err=err,
                clock=tick,
            )
        return code, out.getvalue(), err.getvalue()

    def test_the_limit_is_five_seconds(self):
        self.assertEqual(LIMIT_NANOSECONDS, 5_000_000_000)

    def test_a_slow_file_is_exit_three_with_no_verdict(self):
        code, out, err = self.run_with([0, 0, LIMIT_NANOSECONDS + 1])
        self.assertEqual(code, EXIT_DID_NOT_RUN)
        self.assertEqual(out, "")
        self.assertIn("time limit", err)
        self.assertIn("a.Dockerfile", err)

    def test_a_file_that_stays_within_the_limit_is_judged(self):
        code, _, err = self.run_with([0] * 5000)
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
