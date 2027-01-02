# python-kind: test
"""Inputs that would make a backtracking parser slow (A-4; AC4).

Each that is refused ends with one finding at the start, each that needs
a look-ahead is read and judged, and the work grows in step with the
input. They are in their own file, and in three classes, so that the
coverage run shares their time across its workers.
"""

import unittest

from tests.test_limits import (
    FEW,
    STRUCT,
    _chain_on_many_lines,
    _chain_on_one_line,
    _class,
    _concatenation,
    _else_if_chain,
    _judged,
    _Jump,
    _rules,
    _run,
)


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


class TheHostileInputsThatLookAhead(unittest.TestCase):
    """The inputs that need a look-ahead, in a class of their own."""

    def test_each_that_needs_a_look_ahead_is_read_and_judged(self):
        for label, build in LOOK_AHEAD.items():
            with self.subTest(input=label):
                self.assertNotIn(STRUCT, _rules(build(1000)))


class TheWorkOnHostileInputs(unittest.TestCase):
    """The work grows in step with the input, in a class of its own."""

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
