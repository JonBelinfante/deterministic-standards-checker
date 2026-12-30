# python-kind: test
"""Limits (A-4; PRD AC4; Java decision 008): the limits, end to end.

A file within a limit is judged. A file past the nesting limit or the
literal limit fails STRUCT-001 at line 1, column 1, the same on every
interpreter. Long forms that the parser reads in loops (a concatenation,
an `else if` chain, a member chain), a long file and inputs that would
make a backtracking parser slow are read and judged. The time limit of
five seconds gives exit 3 and no verdict, with a clock that the test
sets, so no test here depends on how fast the machine is.
"""

import io
import json
from pathlib import Path
import tempfile
import unittest

from javacheck import catalogue, cli, config, deadline, nodes
from javacheck.rules import registry
from javacheck.syntax import cursor, lexer
from tests import test_syntax_parse_limits

NAME = "com/example/Tiny.java"
KIND = b"// java-kind: library\n"
HEAD = (
    KIND
    + b"\n"
    + b"package com.example;\n"
    + b"\n"
    + b"/**\n"
    + b" * A holder.\n"
    + b" */\n"
    + b"public final class Tiny {\n"
)
SECOND = 1_000_000_000
DEEP = 300
DATA = catalogue.Catalogue.load()
RULES = registry.all_rules(config.Thresholds())
STRUCT = "JAV-STRUCT-001"
# The few rules that count the work of the parser (`_reads`): the clock
# is read once for every 64 steps of the parser and between the rules,
# so the readings count the same work whatever the rules. Every form at
# its full size is judged by every rule (A-7, Java decision 008).
SHOWN = (
    "JAV-FUNC-001",
    "JAV-FUNC-002",
    "JAV-LAY-005",
    "JAV-NAME-011",
    "JAV-STRUCT-001",
    "JAV-STRUCT-010",
)
FEW = tuple(rule for rule in RULES if rule.rule_id in SHOWN)
type Finding = tuple[str, int, int]


def _class(body: bytes) -> bytes:
    return HEAD + body + b"}\n"


def _still() -> int:
    return 0


class _Jump:
    """A clock that shows 0 for some calls, then another time.

    Attributes:
        calls: How many times it was read.
        after: How many readings show 0.
        later: The time it shows after that.
    """

    def __init__(self, after: int, later: int) -> None:
        self.calls = 0
        self.after = after
        self.later = later

    def __call__(self) -> int:
        self.calls += 1
        return 0 if self.calls <= self.after else self.later


def _run(data: bytes, clock=_still, output_format="json", rules=RULES):
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / NAME
        target.parent.mkdir(parents=True)
        target.write_bytes(data)
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", folder, "--format", output_format, NAME]
        code = cli.main(
            argv, data=DATA, rules=rules, clock=clock, out=out, err=err
        )
    return code, out.getvalue(), err.getvalue()


def _judged(
    data: bytes, clock=_still, rules=RULES
) -> tuple[int, list[Finding]]:
    # Judge a file and list its findings.
    #
    # Args:
    #     data: The bytes of the file.
    #     clock: The clock of the run.
    #     rules: The rules to run.
    #
    # Returns:
    #     The exit code, and the findings as rule, line and column. The
    #     run must give exit 0 or 1 and nothing on standard error.
    code, out, err = _run(data, clock, rules=rules)
    assert code in (0, 1), (code, err)
    assert err == ""
    items = json.loads(out)["files"][0]["findings"]
    return code, [
        (item["rule"], item["location"]["line"], item["location"]["column"])
        for item in items
    ]


def _rules(data: bytes, rules=RULES) -> set[str]:
    return {rule for rule, _, _ in _judged(data, rules=rules)[1]}


def _from_a_deep_caller(frames: int, data: bytes):
    if frames == 0:
        return _judged(data)
    return _from_a_deep_caller(frames - 1, data)


class TheLimitsAreTheDocumentedOnes(unittest.TestCase):
    def test_the_nesting_limit_is_64_levels(self):
        self.assertEqual(cursor.NESTING_LIMIT, 64)

    def test_the_longest_number_is_64_characters(self):
        self.assertEqual(lexer.MAX_NUMBER, 64)

    def test_the_time_limit_is_five_seconds_in_whole_nanoseconds(self):
        self.assertEqual(deadline.LIMIT_NANOSECONDS, 5 * SECOND)


class TheNesting(unittest.TestCase):
    def parentheses(self, depth: int) -> bytes:
        text = "int x = " + "(" * depth + "1" + ")" * depth + ";"
        return _class(f"  {text}\n".encode("ascii"))

    def test_the_class_body_and_63_parentheses_are_64_levels_and_read(self):
        self.assertNotIn(STRUCT, _rules(self.parentheses(63)))

    def test_one_more_parenthesis_is_the_65th_level_and_is_refused(self):
        self.assertEqual(_judged(self.parentheses(64)), (1, [(STRUCT, 1, 1)]))

    def test_each_construct_is_read_at_its_limit_and_refused_one_over(self):
        table = test_syntax_parse_limits.TheLimitsAreHeldOnEveryPython.LIMITS
        for name, (build, most) in table.items():
            with self.subTest(construct=name):
                read = KIND + build(most).encode("ascii")
                refused = KIND + build(most + 1).encode("ascii")
                found = _from_a_deep_caller(DEEP, read)[1]
                self.assertNotIn(STRUCT, [rule for rule, _, _ in found])
                self.assertEqual(
                    _from_a_deep_caller(DEEP, refused), (1, [(STRUCT, 1, 1)])
                )

    def test_deeper_nesting_never_raises_and_is_one_finding(self):
        table = test_syntax_parse_limits.TheLimitsAreHeldOnEveryPython.LIMITS
        for name, (build, _) in table.items():
            for depth in (100, 1000):
                with self.subTest(construct=name, depth=depth):
                    data = KIND + build(depth).encode("ascii")
                    self.assertEqual(
                        _from_a_deep_caller(DEEP, data), (1, [(STRUCT, 1, 1)])
                    )

    def test_the_refusal_is_the_same_in_text(self):
        code, out, err = _run(self.parentheses(64), output_format="text")
        self.assertEqual((code, err), (1, ""))
        self.assertIn(f"{NAME}:1:1  JAV-STRUCT-001", out)


class TheLiterals(unittest.TestCase):
    def literal(self, text: str) -> bytes:
        return _class(f"  int x = {text};\n".encode("ascii"))

    def test_a_number_of_64_characters_is_read_and_65_is_refused(self):
        cases = {
            "decimal": ("1" * 64, "1" * 65),
            "hexadecimal": ("0x" + "1" * 62, "0x" + "1" * 63),
            "binary": ("0b" + "1" * 62, "0b" + "1" * 63),
            "with a suffix": ("1" * 63 + "L", "1" * 64 + "L"),
            "floating point": ("1." + "1" * 62, "1." + "1" * 63),
        }
        for label, (within, past) in cases.items():
            with self.subTest(literal=label):
                self.assertNotIn(STRUCT, _rules(self.literal(within)))
                self.assertEqual(
                    _judged(self.literal(past)), (1, [(STRUCT, 1, 1)])
                )

    def test_a_very_long_string_is_judged_and_is_a_long_line(self):
        data = _class(b'  String x = "' + b"a" * 100_000 + b'";\n')
        found = _rules(data)
        self.assertNotIn(STRUCT, found)
        self.assertIn("JAV-LAY-005", found)

    def test_a_very_long_comment_is_judged_and_is_a_long_line(self):
        data = _class(b"  // " + b"a" * 100_000 + b"\n")
        found = _rules(data)
        self.assertNotIn(STRUCT, found)
        self.assertIn("JAV-LAY-005", found)


def _concatenation(terms: int) -> bytes:
    body = (
        b'  private static final String S = "a"\n'
        + b'      + "a"\n' * (terms - 1)
        + b"      ;\n"
    )
    return _class(body)


def _else_if_chain(branches: int) -> bytes:
    body = (
        b"  void f(int a) {\n    if (a == 0) {\n      a = 1;\n    }"
        + b" else if (a == 1) {\n      a = 2;\n    }" * (branches - 1)
        + b"\n  }\n"
    )
    return _class(body)


def _chain_on_one_line(calls: int) -> bytes:
    body = b"  Object f(Object a) {\n    return a" + b".g()" * calls
    return _class(body + b";\n  }\n")


def _chain_on_many_lines(calls: int) -> bytes:
    body = (
        b"  Object f(Object a) {\n    return a\n"
        + b"        .g()\n" * calls
        + b"        ;\n  }\n"
    )
    return _class(body)


def _methods(count: int) -> bytes:
    method = b"  void m() {\n" + b"    // a line\n" * 8 + b"  }\n\n"
    return _class(method * count)


class TheLongForms(unittest.TestCase):
    """Forms that the parser reads in loops add no level."""

    def test_the_rules_that_show_a_judgement_are_all_there(self):
        self.assertEqual(sorted(rule.rule_id for rule in FEW), sorted(SHOWN))

    def test_a_concatenation_of_10_000_terms_is_judged(self):
        data = _concatenation(10_000)
        self.assertEqual(data.count(b'"a"'), 10_000)
        found = _rules(data)
        self.assertNotIn(STRUCT, found)
        self.assertIn("JAV-STRUCT-010", found)

    def test_an_else_if_chain_of_5000_branches_is_judged(self):
        data = _else_if_chain(5000)
        self.assertEqual(data.count(b"else if"), 4999)
        found = _rules(data)
        self.assertNotIn(STRUCT, found)
        self.assertTrue({"JAV-FUNC-001", "JAV-FUNC-002"} <= found)

    def test_a_member_chain_of_10_000_calls_is_judged(self):
        data = _chain_on_one_line(10_000)
        self.assertEqual(data.count(b".g()"), 10_000)
        found = _rules(data)
        self.assertNotIn(STRUCT, found)
        self.assertIn("JAV-LAY-005", found)

    def test_a_member_chain_with_a_call_on_each_line_is_judged(self):
        found = _rules(_chain_on_many_lines(10_000))
        self.assertNotIn(STRUCT, found)
        self.assertTrue({"JAV-FUNC-002", "JAV-STRUCT-010"} <= found)

    def test_a_long_run_of_comparisons_is_judged(self):
        data = _class(b"  boolean b = " + b"a < " * 5000 + b"b;\n")
        found = _rules(data)
        self.assertNotIn(STRUCT, found)
        self.assertIn("JAV-LAY-005", found)


class TheLongFormsWithEveryRule(unittest.TestCase):
    """The same forms at an eighth of the size, judged by every rule.

    A rule that goes down the tree one frame for each level would fail
    at 1,200 levels, past the 1,000 frames of the interpreter. The forms
    at their full size, with every rule, are in `TheLongForms`.
    """

    def test_every_form_is_judged_by_every_rule(self):
        forms = {
            "a concatenation": (_concatenation(1200), "JAV-STRUCT-010"),
            "an else if chain": (_else_if_chain(1200), "JAV-FUNC-002"),
            "a chain on one line": (_chain_on_one_line(1200), "JAV-LAY-005"),
            "a chain on many lines": (
                _chain_on_many_lines(1200),
                "JAV-FUNC-002",
            ),
            "many methods": (_methods(200), "JAV-NAME-011"),
        }
        for label, (data, shown) in forms.items():
            with self.subTest(form=label):
                found = _rules(data)
                self.assertNotIn(STRUCT, found)
                self.assertIn(shown, found)


class TheRulesShareOneWalk(unittest.TestCase):
    """Every rule reads the one walk of the tree (A-7)."""

    def walks(self, data: bytes) -> int:
        count = []
        original = nodes._Order.__init__

        def counted(order, root):
            count.append(root)
            original(order, root)

        nodes._Order.__init__ = counted
        try:
            _judged(data)
        finally:
            nodes._Order.__init__ = original
        return len(count)

    def test_a_file_is_walked_once_by_all_the_rules(self):
        forms = {
            "a concatenation": _concatenation(300),
            "an else if chain": _else_if_chain(300),
            "a chain on one line": _chain_on_one_line(300),
            "many methods": _methods(40),
        }
        for label, data in forms.items():
            with self.subTest(form=label):
                self.assertEqual(self.walks(data), 1)


class TheLongFile(unittest.TestCase):
    def test_a_file_of_more_than_20_000_lines_is_judged(self):
        data = _methods(2000)
        self.assertGreater(len(data.split(b"\n")), 20_000)
        code, found = _judged(data)
        self.assertEqual(code, 1)
        rules = {rule for rule, _, _ in found}
        self.assertNotIn(STRUCT, rules)
        self.assertIn("JAV-STRUCT-010", rules)
        self.assertEqual(
            [item for item in found if item[0] == "JAV-NAME-011"],
            [("JAV-NAME-011", 9 + 11 * number, 8) for number in range(2000)],
        )

    def test_the_same_long_file_gives_the_same_bytes_twice(self):
        data = _methods(200)
        self.assertEqual(_run(data), _run(data))


# A builder of a file with a piece repeated as many times as it is told.
def _in_a_class(before: bytes, piece: bytes, after: bytes):
    return lambda count: _class(before + piece * count + after)


def _in_a_method(before: bytes, piece: bytes, after: bytes):
    head = b"  void f() {\n    " + before
    return lambda count: _class(head + piece * count + after + b";\n  }\n")


# Forms that nest past the limit or never close: each is refused.
REFUSED = {
    "balanced parentheses": lambda count: _class(
        b"  int x = " + b"(" * count + b"1" + b")" * count + b";\n"
    ),
    "open parentheses": _in_a_class(b"  int x = ", b"(", b";\n"),
    "open generic arguments": _in_a_class(b"  ", b"A<", b"B x;\n"),
    "comparisons that look like generics": _in_a_method(
        b"", b"a < b > (", b""
    ),
    "open lambdas": _in_a_class(b"  Object a = ", b"(a, b) -> ", b"c;\n"),
    "open braces": _in_a_class(b"  Object a = ", b"{", b";\n"),
    "open indexes": _in_a_class(b"  int x = ", b"a[", b";\n"),
    "an unterminated comment": _in_a_class(b"  /* ", b"a", b"\n"),
    "an unterminated string": _in_a_class(b'  String s = "', b"a", b"\n"),
    "an unterminated text block": lambda count: _class(
        b'  String s = """\n' + b"a\n" * count
    ),
}
# Forms that need a look-ahead to read and are read and judged.
LOOK_AHEAD = {
    "casts in a row": _in_a_method(b"int a = ", b"(a)(b)", b"c"),
    "generic casts": _in_a_method(b"int a = ", b"(A<B>)", b"c"),
    "parenthesised sums": _in_a_method(b"int a = ", b"(a) + ", b"c"),
    "comparisons": _in_a_class(b"  boolean b = ", b"a < ", b"b;\n"),
}
GROWING = {
    "a concatenation": _concatenation,
    "an else if chain": _else_if_chain,
    "a chain on one line": _chain_on_one_line,
    "a chain on many lines": _chain_on_many_lines,
}


def _reads(data: bytes) -> int:
    clock = _Jump(10**9, 0)
    _run(data, clock, rules=FEW)
    return clock.calls


class TheHostileInputs(unittest.TestCase):
    """Inputs that slow a backtracking parser end with a verdict."""

    def test_each_that_is_refused_ends_with_one_finding_at_the_start(self):
        for label, build in REFUSED.items():
            with self.subTest(input=label):
                self.assertEqual(_judged(build(5000)), (1, [(STRUCT, 1, 1)]))

    def test_each_that_needs_a_look_ahead_is_read_and_judged(self):
        for label, build in LOOK_AHEAD.items():
            with self.subTest(input=label):
                self.assertNotIn(STRUCT, _rules(build(1000)))

    def test_the_work_grows_in_step_with_the_input(self):
        # The clock is read once for every 64 steps of the parser, so
        # its readings count the work, and the speed of the machine
        # cannot change them. Twice the input must not cost three times
        # the work: a parser that backtracks without a limit would.
        forms = {**REFUSED, **LOOK_AHEAD, **GROWING}
        for label, build in forms.items():
            with self.subTest(input=label):
                once, twice = _reads(build(500)), _reads(build(1000))
                self.assertLess(twice, 3 * once)
                self.assertLess(once, 5000)


class TheTimeLimit(unittest.TestCase):
    SMALL = _class(b"")
    BIG = _class(b"  int a;\n" * 200)

    def test_a_file_that_takes_too_long_gives_exit_3_and_no_verdict(self):
        for output_format in ("json", "text"):
            with self.subTest(output_format=output_format):
                clock = _Jump(1, 6 * SECOND)
                code, out, err = _run(self.SMALL, clock, output_format)
                self.assertEqual((code, out), (3, ""))
                self.assertEqual(
                    err,
                    "javacheck: did not run: the time limit of 5 seconds "
                    f"was reached at {NAME}\n",
                )

    def test_a_file_that_is_slow_to_parse_stops_in_the_parser(self):
        code, out, err = _run(self.BIG, _Jump(1, 6 * SECOND))
        self.assertEqual((code, out), (3, ""))
        self.assertEqual(
            err,
            "javacheck: did not run: the time limit of 5 seconds "
            "was reached at parsing\n",
        )

    def test_a_file_that_is_slow_to_judge_gives_no_verdict(self):
        clock = _Jump(3, 6 * SECOND)
        code, out, err = _run(self.SMALL, clock)
        self.assertEqual((code, out), (3, ""))
        self.assertIn("the time limit of 5 seconds was reached", err)

    def test_exactly_five_seconds_is_within_the_limit(self):
        code, out, err = _run(self.SMALL, _Jump(1, 5 * SECOND))
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(out)

    def test_one_nanosecond_more_is_not(self):
        code, out, err = _run(self.SMALL, _Jump(1, 5 * SECOND + 1))
        self.assertEqual((code, out), (3, ""))
        self.assertIn("time limit of 5 seconds", err)

    def test_a_clock_that_shows_the_same_time_never_stops_a_run(self):
        code, out, err = _run(self.BIG, _still)
        self.assertEqual((code, err), (1, ""))
        self.assertTrue(out)

    def test_the_clock_does_not_change_a_verdict_within_the_limit(self):
        for output_format in ("json", "text"):
            with self.subTest(output_format=output_format):
                first = _run(self.BIG, _still, output_format)
                second = _run(self.BIG, _Jump(1, 4 * SECOND), output_format)
                self.assertEqual(first, second)

    def test_the_system_clock_is_used_when_none_is_given(self):
        code, out, err = _run(self.SMALL, None)
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(out)
