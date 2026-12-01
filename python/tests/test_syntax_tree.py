# python-kind: test
import ast
import io
import unittest
from unittest import mock

from pythoncheck.syntax import errors, tokens, tree


def _limit(text):
    return tree.limit_error(tokens.tokenise(text).tokens)


def _chain(terms, comment=""):
    return "x = " + " + ".join(["1"] * terms) + comment + "\n"


class TheTree(unittest.TestCase):
    def test_a_file_gives_its_tree(self):
        result = tree.build("x = 1\n")
        self.assertIsNone(result.error)
        self.assertIsInstance(result.module, ast.Module)

    def test_a_syntax_error_is_a_result_at_line_1_column_0(self):
        result = tree.build("a = 1\ndef f(:\n")
        self.assertIsNone(result.module)
        self.assertEqual(result.error, errors.ParseError(1, 0, "syntax"))

    def test_the_column_is_0_wherever_python_puts_it(self):
        for text in ("x = (1,\n", "x = 1 +\n", "if x\n    y\n", "x = $\n"):
            with self.subTest(text=text):
                self.assertEqual(tree.build(text).error.column, 0)

    def test_warnings_are_discarded_and_nothing_is_printed(self):
        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            result = tree.build('x = "\\d"\n')
        self.assertIsNone(result.error)
        self.assertEqual(stderr.getvalue(), "")

    def test_a_recursion_error_is_a_nesting_error(self):
        with mock.patch("ast.parse", side_effect=RecursionError):
            result = tree.build("x = 1\n")
        self.assertEqual(result.error, errors.ParseError(1, 0, "nesting"))

    def test_a_memory_error_is_a_nesting_error(self):
        with mock.patch("ast.parse", side_effect=MemoryError):
            self.assertEqual(tree.build("x\n").error.kind, "nesting")

    def test_a_value_error_is_a_syntax_error(self):
        with mock.patch("ast.parse", side_effect=ValueError):
            self.assertEqual(tree.build("x\n").error.kind, "syntax")

    def test_a_syntax_error_with_no_position_is_at_line_1_column_0(self):
        fault = SyntaxError("odd")
        with mock.patch("ast.parse", side_effect=fault):
            self.assertEqual(tree.build("x\n").error,
                             errors.ParseError(1, 0, "syntax"))

    def test_a_null_byte_is_an_error_and_not_an_exception(self):
        self.assertIsNotNone(tree.build("x = '\x00'\n").error)

    def test_the_integer_digit_limit_is_the_same_on_every_python(self):
        text = "x = " + "9" * 4000 + "\n"
        self.assertIsNone(tree.build(text).error)


class TheLimits(unittest.TestCase):
    def test_a_file_within_every_limit_has_no_error(self):
        self.assertIsNone(_limit("x = 1\n"))
        self.assertIsNone(_limit(""))

    def test_bracket_depth_100_is_allowed_and_101_is_not(self):
        ok = "x = " + "(" * 100 + "1" + ")" * 100 + "\n"
        over = "x = " + "(" * 101 + "1" + ")" * 101 + "\n"
        self.assertIsNone(_limit(ok))
        self.assertEqual(_limit(over).kind, "nesting")

    def test_every_kind_of_bracket_counts(self):
        text = "x = " + "[{(" * 34 + "1" + ")}]" * 34 + "\n"
        self.assertEqual(_limit(text).kind, "nesting")

    def test_indent_depth_50_is_allowed_and_51_is_not(self):
        def nested(depth):
            lines = [f"{'    ' * i}if x:" for i in range(depth)]
            return "\n".join(lines + ["    " * depth + "pass", ""])

        self.assertIsNone(_limit(nested(50)))
        self.assertEqual(_limit(nested(51)).kind, "nesting")

    def test_5000_tokens_in_a_logical_line_are_allowed_and_5001_are_not(self):
        self.assertIsNone(_limit(_chain(2499, "  # c")))
        self.assertEqual(_limit(_chain(2500)).kind, "nesting")

    def test_the_count_starts_again_on_each_logical_line(self):
        self.assertIsNone(_limit(_chain(2000) * 5))

    def test_1000_elif_clauses_are_allowed_and_1001_are_not(self):
        head = "if x:\n    pass\n"
        body = "elif x:\n    pass\n"
        self.assertIsNone(_limit(head + body * 1000))
        self.assertEqual(_limit(head + body * 1001).kind, "nesting")

    def test_4000_digits_are_allowed_and_4001_are_not(self):
        self.assertIsNone(_limit("x = " + "9" * 4000 + "\n"))
        self.assertEqual(_limit("x = " + "9" * 4001 + "\n").kind, "integer")

    def test_a_hexadecimal_literal_counts_its_digits_too(self):
        self.assertEqual(_limit("x = 0x" + "f" * 4001 + "\n").kind, "integer")

    def test_the_error_is_at_the_token_that_passes_the_limit(self):
        text = "a = 1\nx = " + "(" * 101 + "1" + ")" * 101 + "\n"
        error = _limit(text)
        self.assertEqual((error.line, error.column), (2, 4 + 100))

    def test_the_limits_are_below_those_of_every_python(self):
        # Python 3.12 fails at about 9,996 terms, 200 brackets and 99
        # indents.
        self.assertLess(tree.LIMITS["bracket depth"], 200)
        self.assertLess(tree.LIMITS["indent depth"], 99)
        self.assertLess(tree.LIMITS["tokens in a logical line"], 2 * 9996)
        self.assertLess(tree.LIMITS["integer digits"], 4300)
        self.assertLess(tree.LIMITS["elif clauses"], 5962)
