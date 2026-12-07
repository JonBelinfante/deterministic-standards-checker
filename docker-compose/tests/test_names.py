# python-kind: test
"""DNS label names (F-3) at their boundaries.

The placeholder list is also checked against NAMING-001 (F-1).
"""

from __future__ import annotations

import unittest

from composecheck import standard
from composecheck.names import dns_label_problem
from tests.test_standard import in_order, text_of


class TheDnsLabel(unittest.TestCase):
    def test_valid_names(self):
        for name in ("web", "2fa", "123-invalid", "a", "a-b-c", "x" * 63):
            with self.subTest(name=name):
                self.assertIsNone(dns_label_problem(name))

    def test_invalid_names(self):
        cases = {
            "": "is empty",
            "x" * 64: "is longer than 63 characters",
            "Web": "contains 'W'",
            "db_primary": "contains '_'",
            "db.primary": "contains '.'",
            "-web": "must not start with a hyphen",
            "web-": "must not end with a hyphen",
        }
        for name, reason in cases.items():
            with self.subTest(name=name):
                self.assertIn(reason, dns_label_problem(name))


class ThePlaceholderList(unittest.TestCase):
    def test_the_placeholder_words_are_in_the_naming_text(self):
        self.assertTrue(
            in_order(text_of("CMP-NAMING-001"), standard.PLACEHOLDER_WORDS)
        )

    def test_the_sections_are_named_in_the_naming_text(self):
        text = text_of("CMP-NAMING-001")
        for noun in ("service", "network", "volume", "secret", "config"):
            self.assertIn(noun, text)
        self.assertEqual(len(standard.NAME_SECTIONS), 5)
