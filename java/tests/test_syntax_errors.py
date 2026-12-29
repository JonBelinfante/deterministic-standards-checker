# python-kind: test
"""The named states of failure."""

import unittest

from javacheck.syntax import errors


class TheNames(unittest.TestCase):
    def test_every_kind_has_a_fixed_message(self):
        for kind, message in errors.KINDS.items():
            with self.subTest(kind=kind):
                self.assertEqual(
                    errors.describe(errors.ParseError(kind)), message
                )
                self.assertTrue(message.isascii())

    def test_an_unknown_kind_is_refused(self):
        with self.assertRaises(ValueError):
            raise errors.ParseError("anything else")

    def test_the_error_holds_no_value_from_the_file(self):
        self.assertEqual(
            list(errors.ParseError.__dataclass_fields__), ["kind"]
        )
