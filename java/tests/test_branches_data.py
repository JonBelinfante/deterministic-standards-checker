# python-kind: test
"""The last branches of the catalogue, exit, literals and parser (A-5).

Each test names the case that no other test of the flavour gives.
"""

import copy
import io
import unittest
from unittest import mock

from javacheck import catalogue, cli, deadline, literals
from javacheck.syntax import lex_numbers, parse
from tests.test_catalogue import DATA, RULE


class TheCatalogue(unittest.TestCase):
    def test_an_identifier_of_another_family_is_refused(self):
        data = copy.deepcopy(DATA)
        data["rules"] = [{**RULE, "id": "JAV-API-001"}]
        with self.assertRaises(catalogue.CatalogueError) as caught:
            catalogue.Catalogue(data)
        self.assertEqual(
            str(caught.exception),
            "rule JAV-API-001: the ID does not match its family 'DOC'",
        )


class TheFaultExit(unittest.TestCase):
    def _exit(self, error):
        err = io.StringIO()
        return cli.fault_exit(error, err), err.getvalue()

    def test_a_fault_of_another_kind_gives_its_class_and_no_message(self):
        code, written = self._exit(ValueError("secret"))
        self.assertEqual(code, 3)
        self.assertEqual(written, "javacheck: did not run: ValueError\n")

    def test_the_time_limit_gives_its_message(self):
        code, written = self._exit(deadline.TimeLimitError("too slow"))
        self.assertEqual(code, 3)
        self.assertEqual(written, "javacheck: did not run: too slow\n")


class TheIntegralValue(unittest.TestCase):
    def test_an_exponent_that_is_not_digits_has_none(self):
        self.assertIsNone(literals.integral_value("1ex"))
        self.assertIsNone(literals._exponent_of("-x"))

    def test_digits_that_are_not_digits_have_none(self):
        self.assertIsNone(literals.integral_value("1x.0"))


class TheClosedLiteral(unittest.TestCase):
    def test_a_literal_that_did_not_end_has_no_end(self):
        self.assertIsNone(lex_numbers._closed("1", None))
        self.assertEqual(lex_numbers._closed("1", 1), 1)


class TheRecursionLimit(unittest.TestCase):
    def test_a_recursion_error_out_of_the_grammar_is_the_nesting_refusal(self):
        data = b"// java-kind: library\nclass A { }\n"
        with mock.patch.object(
            parse.Grammar, "parse_compilation_unit", side_effect=RecursionError
        ):
            result = parse.parse(data)
        self.assertEqual((result.state, result.error.kind),
                         ("not-parsed", "nesting"))
