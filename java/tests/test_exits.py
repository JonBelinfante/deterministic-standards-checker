# python-kind: test
"""The exit codes (C-5)."""

import unittest

from javacheck import exits


class TheCodes(unittest.TestCase):
    def test_the_four_codes(self):
        self.assertEqual(exits.EXIT_CONFORMS, 0)
        self.assertEqual(exits.EXIT_DOES_NOT_CONFORM, 1)
        self.assertEqual(exits.EXIT_INPUT_ERROR, 2)
        self.assertEqual(exits.EXIT_DID_NOT_RUN, 3)

    def test_the_codes_are_the_same_as_the_other_checkers(self):
        codes = [
            exits.EXIT_CONFORMS,
            exits.EXIT_DOES_NOT_CONFORM,
            exits.EXIT_INPUT_ERROR,
            exits.EXIT_DID_NOT_RUN,
        ]
        self.assertEqual(codes, [0, 1, 2, 3])

    def test_did_not_run_keeps_its_reason(self):
        error = exits.DidNotRunError("a rule raised")
        self.assertEqual(error.reason, "a rule raised")
        self.assertEqual(str(error), "a rule raised")

    def test_did_not_run_is_an_exception(self):
        with self.assertRaises(exits.DidNotRunError):
            raise exits.DidNotRunError("x")
