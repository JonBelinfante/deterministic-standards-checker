# python-kind: test
"""The security rules R11-1 and R11-2: SEC-001 to SEC-011."""

import unittest

from pythoncheck.rules import security
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

LIB = "# python-kind: library\n"


def _source_of(text: str) -> Source:
    raw = text.encode("utf-8")
    return Source("a.py", raw, parse.parse(raw))


def _positions(rule, text: str) -> list[tuple[int, int]]:
    outcome = rule.check(_source_of(text))
    return [(item.line, item.column) for item in outcome.findings]


class EverySecurityRule(unittest.TestCase):
    def test_a_file_that_does_not_parse_is_not_judged(self):
        for cls in security.RULES:
            outcome = cls().check(_source_of(LIB + "def (:\n"))
            self.assertFalse(outcome.applicable, cls.rule_id)

    def test_a_file_with_nothing_to_judge_has_no_finding(self):
        for cls in security.RULES:
            outcome = cls().check(_source_of(LIB + "VALUE = 1\n"))
            self.assertEqual(outcome.findings, (), cls.rule_id)

    def test_the_profiles_are_those_of_the_standard(self):
        expected = {"PYT-SEC-006": ("S", "L")}
        for cls in security.RULES:
            profiles = expected.get(cls.rule_id, ("S", "L", "T"))
            self.assertEqual(cls.profiles, profiles, cls.rule_id)
        self.assertEqual(
            [cls.rule_id[-3:] for cls in security.RULES],
            ["001", "002", "003", "005", "006", "007", "008", "009", "010",
             "011"])


class TheSecurityRules(unittest.TestCase):
    def test_a_module_collection_may_list_a_bare_temporary_folder(self):
        text = LIB + ("A: tuple[str, ...]\n"
                      "B = C = ('/tmp', *A, 1)\n"
                      "D = '/var/tmp', '/tmp'\n")
        self.assertEqual(_positions(security.FixedTemporaryPath(), text), [])

    def test_only_the_bare_folder_in_a_listing_is_allowed(self):
        text = LIB + "A = ['/tmp', '/tmp/x']\nA += ['/tmp']\n"
        self.assertEqual(_positions(security.FixedTemporaryPath(), text),
                         [(2, 14), (3, 7)])

    def test_the_finding_for_a_secret_names_the_variable_not_the_value(self):
        text = LIB + "DB_PASSWORD = 'hunter2'\n"
        outcome = security.SecretsInSource().check(_source_of(text))
        self.assertEqual([item.detail for item in outcome.findings],
                         ["a string assigned to `DB_PASSWORD`"])

    def test_a_relative_import_of_a_debugger_name_is_not_a_debugger(self):
        text = LIB + "from . import pdb\n"
        self.assertEqual(_positions(security.NoDebugger(), text), [])

    def test_an_empty_f_string_starts_with_no_query(self):
        text = LIB + "VALUE = cursor.execute(f'')\n"
        self.assertEqual(_positions(security.SqlByFormatting(), text), [])

    def test_a_subscript_target_has_no_sensitive_name(self):
        text = LIB + "VALUE = {}\nVALUE['password'] = 'x'\n"
        self.assertEqual(_positions(security.SecretsInSource(), text), [])
