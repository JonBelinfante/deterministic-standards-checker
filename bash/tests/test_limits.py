# python-kind: test
"""Test the two limits that protect the checker from a huge file.

The two limits that keep a hostile or huge file from hurting the checker
(decisions 015 and 016).

Nesting: the parser refuses more than 64 levels, at a fixed number, so
every machine agrees. The file then fails under PRS-001. The time limit:
one file may take five seconds. A file over it gets no verdict and exit
3, never a pass or a fail.
"""
import functools
import io
import itertools
from pathlib import Path
import sys
import unittest
from unittest import mock

from bashcheck import outline
from bashcheck.catalogue import Catalogue
from bashcheck.cli import main
from bashcheck.config import Thresholds
from bashcheck.deadline import LIMIT_SECONDS, Deadline, TimeLimitExceeded
from bashcheck.orchestrator import InternalError, Orchestrator
from bashcheck.outline.cursor import MAX_NESTING
from bashcheck.rules.base import Outcome, Rule
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from tests.helpers import TESTDATA

NESTED = {
    "command substitution": lambda depth: "echo "
    + "$(" * depth
    + "x"
    + ")" * depth
    + "\n",
    "process substitution": lambda depth: "cat "
    + "<(" * depth
    + "x"
    + ")" * depth
    + "\n",
    "braces": lambda depth: "{ " * depth + "x; " + "}; " * depth + "\n",
    "if": lambda depth: "if a; then " * depth + "x; " + "fi; " * depth + "\n",
    "case": lambda depth: "case a in b) " * depth
    + "x;; "
    + "esac; " * depth
    + "\n",
    "default value": lambda depth: "echo "
    + "${a:-" * depth
    + "x"
    + "}" * depth
    + "\n",
    "arithmetic": lambda depth: "echo "
    + "$((" * depth
    + "1"
    + "))" * depth
    + "\n",
    "quoted substitution": lambda depth: "echo "
    + '"$(' * depth
    + "x"
    + ')"' * depth
    + "\n",
}


def deepest_accepted(make):
    """Find the deepest nesting that parses.

    Args:
        make: Builds a script of a given depth.

    Returns:
        The depth.
    """
    for depth in itertools.count(1):
        try:
            outline.parse(make(depth + 1))
        except outline.ParseError:
            break
    return depth


@functools.lru_cache(maxsize=None)
def deepest(name):
    """Find the deepest level of a construct that parses.

    The deepest level of the construct that parses, found once for the
    construct.

    Args:
        name: The construct.

    Returns:
        The depth.
    """
    return deepest_accepted(NESTED[name])


class NestingIsBounded(unittest.TestCase):
    def test_the_limit_is_a_fixed_number(self):
        self.assertEqual(MAX_NESTING, 64)

    def test_the_limit_does_not_depend_on_python_recursion_limit(self):
        old = sys.getrecursionlimit()
        try:
            sys.setrecursionlimit(old + 500)
            with self.assertRaises(outline.ParseError):
                outline.parse(NESTED["command substitution"](400))
        finally:
            sys.setrecursionlimit(old)

    def test_text_read_inside_other_text_counts_the_levels_it_sits_in(self):
        # a here-document body and a backtick are read by a parser of
        # their own, which must start at the level it is in
        deep = (
            "echo "
            + "$(" * 30
            + "cat <<EOF\n$("
            + "$(" * 25
            + "x"
            + ")" * 26
            + "\nEOF\n"
            + ")" * 30
            + "\n"
        )
        with self.assertRaises(outline.ParseError):
            outline.parse(deep)


class _NestedConstructMixin:
    """Test the limit for one construct.

    The limit for one construct. Each construct is its own test class,
    so the coverage run (covtrace) can give each to a different worker.
    """

    construct = ""

    def test_it_has_a_depth_that_parses_and_one_that_does_not(self):
        make = NESTED[self.construct]
        depth = deepest(self.construct)
        self.assertGreaterEqual(depth, 20)  # real scripts use far fewer levels
        with self.assertRaises(outline.ParseError) as ctx:
            outline.parse(make(depth + 1))
        self.assertIn(
            f"nested more than {MAX_NESTING} levels deep", str(ctx.exception)
        )

    def test_a_file_far_beyond_the_limit_is_refused_and_does_not_crash(self):
        with self.assertRaises(outline.ParseError):
            outline.parse(NESTED[self.construct](5000))

    def test_the_whole_checker_reports_prs_001_and_never_a_traceback(self):
        out, err = io.StringIO(), io.StringIO()
        text = "#!/usr/bin/env bash\n" + NESTED[self.construct](3000)
        code = main(
            ["check", "--root", "r", "r/deep.sh"],
            out,
            err,
            reader=lambda path: text.encode(),
        )
        self.assertEqual((code, err.getvalue()), (1, ""))
        self.assertIn("BSH-PRS-001", out.getvalue())
        self.assertIn("nested more than 64 levels deep", out.getvalue())

    def test_every_rule_survives_a_file_at_the_limit(self):
        orchestrator = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        )
        source = SourceFile(
            "deep.sh",
            (
                "#!/usr/bin/env bash\n"
                + NESTED[self.construct](deepest(self.construct))
            ).encode(),
        )
        verdict = orchestrator.check(
            [source]
        )  # a RecursionError here would be the failure
        self.assertEqual(len(verdict.files), 1)


class NestedCommandSubstitution(_NestedConstructMixin, unittest.TestCase):
    construct = "command substitution"


class NestedProcessSubstitution(_NestedConstructMixin, unittest.TestCase):
    construct = "process substitution"


class NestedBraces(_NestedConstructMixin, unittest.TestCase):
    construct = "braces"


class NestedIf(_NestedConstructMixin, unittest.TestCase):
    construct = "if"


class NestedCase(_NestedConstructMixin, unittest.TestCase):
    construct = "case"


class NestedDefaultValue(_NestedConstructMixin, unittest.TestCase):
    construct = "default value"


class NestedArithmetic(_NestedConstructMixin, unittest.TestCase):
    construct = "arithmetic"


class NestedQuotedSubstitution(_NestedConstructMixin, unittest.TestCase):
    construct = "quoted substitution"


class EveryConstructIsTested(unittest.TestCase):
    def test_each_construct_has_its_own_class(self):
        tested = {
            cls.construct for cls in _NestedConstructMixin.__subclasses__()
        }
        self.assertEqual(tested, set(NESTED))


class FakeClock:
    """A clock the test moves by hand.

    A clock the test moves by hand: each reading is `step` seconds after
    the one before.

    Attributes:
        now: The time of the next reading.
        step: Seconds between readings.
    """

    def __init__(self, step):
        self.now, self.step = 0, step

    def __call__(self):
        self.now += self.step
        return self.now


class TheDeadline(unittest.TestCase):
    def test_the_limit_is_five_seconds(self):
        self.assertEqual(LIMIT_SECONDS, 5)

    def test_exactly_at_the_limit_is_allowed(self):
        times = iter([0, 5])
        Deadline(5, lambda: next(times)).check()

    def test_over_the_limit_raises(self):
        times = iter([0, 5.001])
        with self.assertRaises(TimeLimitExceeded):
            Deadline(5, lambda: next(times)).check()

    def test_the_message_names_the_limit(self):
        times = iter([0, 9])
        with self.assertRaises(TimeLimitExceeded) as ctx:
            Deadline(5, lambda: next(times)).check()
        self.assertIn("5 seconds", str(ctx.exception))

    def test_the_default_clock_is_looked_up_when_a_deadline_is_made(self):
        with (
            mock.patch(
                "bashcheck.deadline.time.monotonic", side_effect=[0, 100]
            ),
            self.assertRaises(TimeLimitExceeded),
        ):
            Deadline().check()


class Slow(Rule):
    """A rule that takes too long."""

    rule_id = "BSH-HDR-001"

    def check(self, source, config):
        """Take longer than the time limit.

        Args:
            source: The file.
            config: The thresholds.

        Returns:
            An outcome.
        """
        return Outcome(True, [])


class OneFileOverTheLimit(unittest.TestCase):
    def orchestrator(self, step, rules=None):
        return Orchestrator(
            Catalogue.load(),
            rules or [Slow()],
            Thresholds(),
            new_deadline=lambda: Deadline(5, FakeClock(step)),
        )

    def test_a_file_within_the_limit_gets_its_verdict(self):
        verdict = self.orchestrator(step=0.001).check(
            [SourceFile("a.sh", b"echo hi\n")]
        )
        self.assertEqual(len(verdict.files), 1)

    def test_a_file_over_the_limit_between_rules_is_an_internal_error(self):
        with self.assertRaises(InternalError) as ctx:
            self.orchestrator(step=10).check(
                [SourceFile("a.sh", b"echo hi\n")]
            )
        self.assertIn("a.sh took longer than 5 seconds", str(ctx.exception))

    def test_a_file_over_the_limit_while_parsing_is_an_internal_error(self):
        with self.assertRaises(InternalError) as ctx:
            self.orchestrator(step=10, rules=all_rules()[:1]).check(
                [SourceFile("a.sh", b"echo hi\n")]
            )
        self.assertIn("took longer than 5 seconds", str(ctx.exception))
        self.assertNotIn(
            "failed on", str(ctx.exception)
        )  # not blamed on a rule

    def test_the_parse_itself_stops_between_tokens(self):
        calls = []

        def checkpoint():
            calls.append(1)
            if len(calls) > 3:
                raise TimeLimitExceeded("stop")

        with self.assertRaises(TimeLimitExceeded):
            outline.parse("a\nb\nc\nd\ne\nf\n", checkpoint)

    def test_each_file_gets_its_own_time(self):
        made = []

        def new_deadline():
            made.append(1)
            return Deadline(5, FakeClock(0.001))

        orchestrator = Orchestrator(
            Catalogue.load(), [Slow()], Thresholds(), new_deadline=new_deadline
        )
        orchestrator.check(
            [SourceFile("a.sh", b"x\n"), SourceFile("b.sh", b"y\n")]
        )
        self.assertEqual(len(made), 2)

    def test_the_command_line_gives_no_verdict_and_exit_3(self):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch(
            "bashcheck.deadline.time.monotonic", side_effect=range(0, 1000, 10)
        ):
            code = main(
                ["check", "--root", "r", "r/a.sh"],
                out,
                err,
                reader=lambda path: b"echo hi\n",
            )
        self.assertEqual(code, 3)
        self.assertEqual(out.getvalue(), "")
        self.assertIn(
            "internal error: a.sh took longer than 5 seconds", err.getvalue()
        )


class TheTimeTarget(unittest.TestCase):
    """Show that a large input fits well inside the time limit.

    The 5 seconds is a promise about real work, so one realistic large
    input must fit well inside it.
    """

    def test_a_file_of_about_two_thousand_lines_is_checked_inside_the_limit(
        self,
    ):
        with open(
            str(Path(TESTDATA, "comfort", "whole-script-proof.sh")),
            encoding="utf-8",
        ) as handle:
            text = handle.read()
        header, body = text.split("\n", 1)
        big = header + "\n" + "\n".join([body] * 9)
        self.assertGreater(big.count("\n"), 1900)
        out, err = io.StringIO(), io.StringIO()
        code = main(
            ["check", "--root", "r", "r/big.sh"],
            out,
            err,
            reader=lambda path: big.encode(),
        )
        self.assertIn(code, (0, 1))  # a verdict, not exit 3
        self.assertEqual(err.getvalue(), "")
