# python-kind: test
"""The nesting limit of 64 levels, held on every Python."""

import inspect
import sys
import types
import unittest

from javacheck.syntax.parse import parse
from tests.test_syntax_parse import failed


def from_a_deep_caller(frames, text):
    """Parse a text from a call stack with this many frames above it.

    Args:
        frames: How many calls to make before the parse.
        text: The Java text to parse.

    Returns:
        The parse result.
    """
    if frames == 0:
        return parse(text.encode())
    return from_a_deep_caller(frames - 1, text)


def stack_depth():
    """Count the frames of the call stack, this function's included.

    Returns:
        The number of frames from this one to the outermost.
    """
    count, frame = 0, inspect.currentframe()
    while frame is not None:
        count, frame = count + 1, frame.f_back
    return count


def switches(depth):
    """A class whose method holds switch statements this many deep.

    Args:
        depth: The number of switch statements, one in the next.

    Returns:
        The Java text.
    """
    return (
        "class A { void f(int a) { "
        + "switch (a) { case 1: " * depth
        + ";"
        + "}" * depth
        + " } }"
    )


def anonymous_field(depth):
    """A class whose field holds anonymous classes this many deep.

    Args:
        depth: The number of anonymous classes, one in the next.

    Returns:
        The Java text.
    """
    return (
        "class X { Object o = "
        + "new A() { Object o = " * depth
        + "null; "
        + "}; " * depth
        + "}"
    )


class TheLimitsAreHeldOnEveryPython(unittest.TestCase):
    LIMITS = types.MappingProxyType({
        # name: (builder, the most levels of it that are read; one more
        # is refused as nesting) The class body takes one level, so a
        # construct inside it has 63 left.
        "parentheses": (
            lambda depth: "class A { int x = "
            + "(" * depth
            + "1"
            + ")" * depth
            + "; }",
            63,
        ),
        "blocks": (
            lambda depth: "class A { void f() { "
            + "{" * depth
            + "}" * depth
            + " } }",
            62,
        ),
        "calls": (
            lambda depth: "class A { int x = "
            + "f(" * depth
            + "1"
            + ")" * depth
            + "; }",
            63,
        ),
        "generic arguments": (
            lambda depth: "class A { "
            + "L<" * depth
            + "X"
            + ">" * depth
            + " x; }",
            63,
        ),
        "member classes": (
            lambda depth: "class A { "
            + "class B { " * depth
            + "}" * depth
            + " }",
            63,
        ),
        "local classes": (
            lambda depth: "class A { void f() { "
            + "class B { void f() { " * depth
            + "}  }" * depth
            + " } }",
            31,
        ),
        "lambdas": (
            lambda depth: "class A { Object o = " + "() -> " * depth + "1; }",
            63,
        ),
        "array initialisers": (
            lambda depth: "class A { Object o = "
            + "{" * depth
            + "}" * depth
            + "; }",
            63,
        ),
        "indexes": (
            lambda depth: "class A { int x = "
            + "a[" * depth
            + "1"
            + "]" * depth
            + "; }",
            63,
        ),
        "switch statements": (
            lambda depth: "class A { void f(int a) { "
            + "switch (a) { case 1: " * depth
            + ";"
            + "}" * depth
            + " } }",
            31,
        ),
        "switch expressions": (
            lambda depth: "class A { int f(int a) { return "
            + "switch (a) { default -> " * depth
            + "1"
            + "; }" * depth
            + "; } }",
            31,
        ),
        "conditionals": (
            lambda depth: "class A { int x = "
            + "a ? 1 : (" * depth
            + "1"
            + ")" * depth
            + "; }",
            31,
        ),
        "try": (
            lambda depth: "class A { void f() { "
            + "try {" * depth
            + "} finally { }" * depth
            + " } }",
            62,
        ),
        "anonymous classes in a method": (
            lambda depth: "class X { void f() { "
            + "new A() { void f() { " * depth
            + "}  }; " * depth
            + " } }",
            15,
        ),
        "anonymous classes in a field": (
            lambda depth: "class X { Object o = "
            + "new A() { Object o = " * depth
            + "null; "
            + "}; " * depth
            + "}",
            21,
        ),
    })

    def test_each_construct_is_read_at_the_limit_and_refused_one_over(self):
        # Java decision 008: 64 levels, with the caller 300 frames deep,
        # on every Python.
        for name, (build, most) in self.LIMITS.items():
            with self.subTest(construct=name, version=sys.version_info[:2]):
                self.assertEqual(
                    from_a_deep_caller(300, build(most)).state, "parsed"
                )
                over = from_a_deep_caller(300, build(most + 1))
                self.assertEqual(
                    (over.state, over.error.kind), ("not-parsed", "nesting")
                )

    def test_a_hundred_levels_of_anything_never_raise(self):
        for name, (build, _) in self.LIMITS.items():
            for depth in (1, 100, 101, 200):
                with self.subTest(construct=name, depth=depth):
                    result = from_a_deep_caller(300, build(depth))
                    self.assertIn(
                        (result.state, result.error and result.error.kind),
                        (("parsed", None), ("not-parsed", "nesting")),
                    )

    def test_a_switch_counts_as_two_levels(self):
        self.assertEqual(parse(switches(31).encode()).state, "parsed")
        self.assertTrue(failed(switches(32), "nesting"))

    def test_an_anonymous_body_counts_as_three_levels(self):
        self.assertEqual(parse(anonymous_field(21).encode()).state, "parsed")
        self.assertTrue(failed(anonymous_field(22), "nesting"))

    def test_loops_have_no_limit(self):
        chain = "class A { int x = 1" + " + 1" * 5000 + "; }"
        self.assertEqual(parse(chain.encode()).state, "parsed")
        branches = (
            "class A { void f() { if (a) { } "
            + "else if (a) { } " * 5000
            + " } }"
        )
        self.assertEqual(parse(branches.encode()).state, "parsed")
        members = "class A { int x = a" + ".b()" * 5000 + "; }"
        self.assertEqual(parse(members.encode()).state, "parsed")

    def test_a_recursion_error_is_the_nesting_error(self):
        # The same file is read with little room left on the stack: the
        # answer is a state, not a raise.
        text = (
            "class A { int x = " + "f(" * 63 + "1" + ")" * 63 + "; }"
        ).encode()

        def deep(count):
            if count == 0:
                return parse(text)
            return deep(count - 1)

        room = sys.getrecursionlimit() - stack_depth()
        result = deep(room - 20)
        self.assertEqual(
            (result.state, result.error.kind), ("not-parsed", "nesting")
        )
        self.assertEqual(deep(0).state, "parsed")

    def test_no_code_changes_the_recursion_limit(self):
        before = sys.getrecursionlimit()
        parse(b"class A { }")
        self.assertEqual(sys.getrecursionlimit(), before)
