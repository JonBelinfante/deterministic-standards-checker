# python-kind: test
"""Pattern facts (F-9): compiling as data, and the catastrophic shapes."""

import re
import unittest
import warnings
from unittest import mock

from pythoncheck import regex


def kinds(text: str, verbose: bool = False) -> list:
    return list(regex.tokens(text, verbose))


VALID = (
    "", "a", "abc", r"\d+", r"^\s*$", r"[a-z]+", r"[^a]", r"[]a]", r"[[]",
    r"(a|b)", r"(?:a)", r"(?P<name>a)(?P=name)", r"(?i)a", r"(?s:a)",
    r"(?=a)", r"(?!a)", r"(?<=a)b", r"(?<!a)b", r"(?>a)", r"(?#comment)a",
    r"a{2}", r"a{2,}", r"a{,3}", r"a{1,3}?", r"a*+", r"a++", r"a{1,2}+",
    r"\\z", r"\\\\z", r"[\\z]", r"\x41",
    r"\u0041", r"(a)(?(1)b|c)", "a{", "a{}",
    "a{1", "a{x}", "a{1,2,3}", r"\A\Z\b\B", "\x00", "é+",
    r"(a+)+$", r"(a*)*", r"(.*)*",
)
INVALID = (
    "(", ")", "[a", "*", "+", "?", "a**", "a{2,1}", "(?P<1>a)", "\\",
    r"(?<=a+)b", r"\1", r"(?z)", r"(?P=x)", r"a)", r"(?P<n>a)(?P<n>b)",
    r"\8", r"[b-a]", r"(?<!a*)b", r"\z", r"a\z", r"\zb", r"(\z)",
    r"\\\z",
)


class TheTokens(unittest.TestCase):
    def test_each_kind_of_token(self):
        self.assertEqual(
            kinds(r"a\d[x](?:b)*"),
            [("atom", ""), ("escape", "d"), ("class", ""), ("open", ""),
             ("atom", ""), ("atom", ""), ("close", ""), ("quant", True)],
        )

    def test_a_group_prefix_is_not_a_repeat(self):
        for text in ("(?:a)", "(?=a)", "(?!a)", "(?P<n>a)", "(?i)"):
            with self.subTest(text=text):
                self.assertNotIn(("quant", False), kinds(text))

    def test_each_repeat_says_whether_it_has_no_upper_bound(self):
        cases = {
            "a*": True, "a+": True, "a?": False, "a{2}": False,
            "a{2,3}": False, "a{,3}": False, "a{2,}": True, "a{,}": True,
            "a*?": True, "a+?": True, "a??": False, "a*+": True,
            "a{2,}+": True, "a{2}?": False,
        }
        for text, unbounded in cases.items():
            with self.subTest(text=text):
                self.assertEqual(kinds(text)[-1], ("quant", unbounded))
                self.assertEqual(len(kinds(text)), 2)

    def test_a_brace_that_is_not_a_repeat_is_a_plain_character(self):
        for text in ("a{", "a{}", "a{1", "a{x}", "a{1,2,3}", "a{ 1}",
                     "a{١}"):
            with self.subTest(text=text):
                self.assertNotIn("quant", [k for k, _ in kinds(text)])

    def test_a_class_hides_what_is_in_it(self):
        for text in ("[(a+)+]", "[\\]+]", "[]+]", "[^]+]", "[a+", "[\\"):
            with self.subTest(text=text):
                self.assertEqual(kinds(text), [("class", "")])

    def test_an_escape_hides_the_next_character(self):
        self.assertEqual(kinds(r"\(\+\\"),
                         [("escape", "("), ("escape", "+"), ("escape", "\\")])
        self.assertEqual(kinds("\\"), [("escape", "")])

    def test_a_comment_gives_nothing(self):
        self.assertEqual(
            kinds("(?#a+)+)b"),
            [("quant", True), ("close", ""), ("atom", "")],
        )
        self.assertEqual(kinds("(?#unterminated"), [])

    def test_a_verbose_comment_gives_nothing_only_in_verbose_mode(self):
        self.assertEqual(kinds("a # (\nb", verbose=True),
                         [("atom", ""), ("atom", "")])
        self.assertEqual(kinds("a #(", verbose=True), [("atom", "")])
        self.assertEqual(kinds(" \t\n\r\v\f", verbose=True), [])
        self.assertEqual(len(kinds(" ", verbose=False)), 1)
        self.assertIn(("open", ""), kinds("a #(", verbose=False))

    def test_a_hash_in_a_class_is_not_a_comment(self):
        self.assertEqual(kinds("[#(]", verbose=True), [("class", "")])


class TheDepth(unittest.TestCase):
    def test_the_deepest_nesting_of_parentheses(self):
        cases = {
            "": 0, "a": 0, "()": 1, "()()": 1, "(())": 2, "(()(()))": 3,
            "(?:(?:a))": 2, r"\(\(": 0, "[(((]": 0, ")": 0, "))((": 2,
            "(?#(((()": 0,
        }
        for text, depth in cases.items():
            with self.subTest(text=text):
                self.assertEqual(regex.max_depth(text), depth)

    def test_a_pattern_of_bytes_is_read_too(self):
        self.assertEqual(regex.max_depth(b"((a))"), 2)


class TheCompiling(unittest.TestCase):
    def test_a_valid_pattern_compiles(self):
        for pattern in VALID:
            with self.subTest(pattern=pattern):
                self.assertTrue(regex.compiles(pattern))

    def test_an_invalid_pattern_does_not(self):
        for pattern in INVALID:
            with self.subTest(pattern=pattern):
                self.assertFalse(regex.compiles(pattern))

    def test_z_is_an_error_on_every_interpreter(self):
        self.assertFalse(regex.compiles(r"\z"))
        self.assertTrue(regex.compiles(r"\\z"))
        self.assertFalse(regex.compiles(r"\\\z"))
        self.assertTrue(regex.compiles(r"[a]z"))

    def test_100_levels_are_allowed_and_101_are_not(self):
        self.assertTrue(regex.compiles("(" * 100 + "a" + ")" * 100))
        self.assertFalse(regex.compiles("(" * 101 + "a" + ")" * 101))
        self.assertTrue(regex.compiles("(?:" * 100 + "a" + ")" * 100))
        self.assertFalse(regex.compiles("(?:" * 101 + "a" + ")" * 101))

    def test_a_very_deep_pattern_does_not_compile_and_does_not_fail(self):
        self.assertFalse(regex.compiles("(" * 5000 + "a" + ")" * 5000))

    def test_the_longest_patterns_the_tests_try_compile(self):
        self.assertTrue(regex.compiles("a" * 100000))
        self.assertTrue(regex.compiles("(a)" * 5000))
        self.assertTrue(regex.compiles("a{1000000}"))
        self.assertTrue(regex.compiles("((a{1000}){1000}){1000}"))

    def test_a_pattern_of_bytes(self):
        self.assertTrue(regex.compiles(rb"\d+"))
        self.assertFalse(regex.compiles(b"("))
        self.assertFalse(regex.compiles(rb"\z"))

    def test_the_verbose_flag_is_passed_on(self):
        layout = "a +  # one or more\n(b)"
        self.assertTrue(regex.compiles(layout, verbose=True))
        self.assertTrue(regex.compiles("a # (\nb", verbose=True))
        self.assertFalse(regex.compiles("a # (\nb"))
        self.assertFalse(regex.compiles("a # (\nb", verbose=False))

    def test_a_comment_in_verbose_mode_does_not_count_for_depth(self):
        text = "a # " + "(" * 200 + "\nb"
        self.assertTrue(regex.compiles(text, verbose=True))

    def test_a_warning_is_not_shown_or_raised(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertTrue(regex.compiles("[[a]"))
            self.assertTrue(regex.compiles("[a||b]"))

    def test_the_pattern_is_compiled_and_never_matched(self):
        with mock.patch("re.compile") as compile_:
            self.assertTrue(regex.compiles("(a+)+$"))
        compile_.assert_called_once_with("(a+)+$", 0)
        self.assertEqual(compile_.return_value.mock_calls, [])

    def test_the_hostile_patterns_compile_without_matching(self):
        for pattern in ("(a+)+$", "(a|aa)+$", "(a*)*b", "(.*a){20}"):
            with self.subTest(pattern=pattern):
                self.assertTrue(regex.compiles(pattern))

    def test_it_agrees_with_re_apart_from_the_fixed_cases(self):
        for pattern in VALID + INVALID:
            if "\\z" in pattern:
                continue
            try:
                re.compile(pattern)
                expected = True
            except re.error:
                expected = False
            with self.subTest(pattern=pattern):
                self.assertEqual(regex.compiles(pattern), expected)


class TheCatastrophicShapes(unittest.TestCase):
    def test_a_repeated_group_that_holds_a_repeat_is_found(self):
        for pattern in (
            "(a+)+", "(a*)*", "(.*)*", "(a+)*", "(a*)+", "(a+){2,}",
            "(a{2,})+", "(?:a+)+", "((a+))+", "(a+b?)+", "(a|b+)*",
            "(a+)+$", "^(a+)+$", "x(a+)+y", "(a++)+", "(a+)+?", "(a+)*+",
            "(?P<n>a+)+", "((a)+)+", "((a)*b)*", "(?:(?:a+)b)+",
            "(a+|b)+c", "((a+)b)+", "(a{1,}){1,}", "(a+)+" * 2,
        ):
            with self.subTest(pattern=pattern):
                self.assertTrue(regex.catastrophic(pattern))

    def test_a_pattern_without_the_shape_is_not_found(self):
        for pattern in (
            "", "a+", "a+b+", "(a+)", "(a+)?", "(a+){1,3}", "(a{1,3})+",
            "(ab)+", "(a|b)*", "(a)+(b)+", "a+(b)", r"\(a+\)+", "[(a+)+]",
            "(?#(a+)+)", "(a?)+", "(a)?+", "(?:a?)*", ")+", "()+", "(a+)b+",
            "(a+)(b+)", "(a{2})+", "((a)+b)", "(?=a+)b", "(a+)\\+",
        ):
            with self.subTest(pattern=pattern):
                self.assertFalse(regex.catastrophic(pattern))

    def test_an_unmatched_parenthesis_is_not_an_error(self):
        self.assertFalse(regex.catastrophic("a)+"))
        self.assertTrue(regex.catastrophic("))(a+)+"))
        self.assertFalse(regex.catastrophic("((a+)"))

    def test_a_group_that_closes_keeps_what_it_held_for_the_group_above(self):
        self.assertTrue(regex.catastrophic("(b(a+))+"))
        self.assertFalse(regex.catastrophic("(b(a+))"))

    def test_a_pattern_of_bytes_and_verbose_mode(self):
        self.assertTrue(regex.catastrophic(b"(a+)+"))
        self.assertFalse(regex.catastrophic(b"(a+)"))
        self.assertFalse(regex.catastrophic("(a+) # )+\n", verbose=True))
        self.assertTrue(regex.catastrophic("(a+)  # c\n +", verbose=True))
        self.assertFalse(regex.catastrophic("(a+) +", verbose=False))
        self.assertTrue(regex.catastrophic("(a+) +", verbose=True))

    def test_a_very_long_pattern_is_read_in_one_pass(self):
        self.assertFalse(regex.catastrophic("(a+)" * 20000))
        self.assertTrue(regex.catastrophic("(" * 3000 + "a+" + ")" * 3000
                                           + "+"))


if __name__ == "__main__":
    unittest.main()
