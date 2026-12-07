# python-kind: test
import unittest

from pythoncheck.syntax import errors


class TheErrors(unittest.TestCase):
    def test_an_error_has_a_line_a_column_and_a_kind(self):
        error = errors.ParseError(3, 4, "syntax")
        self.assertEqual((error.line, error.column, error.kind),
                         (3, 4, "syntax"))

    def test_an_error_cannot_be_changed(self):
        error = errors.ParseError(1, 0, "syntax")
        with self.assertRaises(AttributeError):
            error.line = 2

    def test_every_kind_has_one_fixed_message(self):
        for kind in errors.KINDS:
            with self.subTest(kind=kind):
                error = errors.ParseError(1, 0, kind)
                self.assertEqual(errors.describe(error), errors.KINDS[kind])
                self.assertTrue(errors.describe(error))

    def test_a_message_names_no_text_of_the_file(self):
        for message in errors.KINDS.values():
            self.assertNotIn('"', message)
            self.assertNotIn("'", message)

    def test_the_kinds_are_the_five_of_the_design(self):
        self.assertEqual(
            sorted(errors.KINDS),
            ["integer", "memory", "nesting", "syntax", "tokens"],
        )
