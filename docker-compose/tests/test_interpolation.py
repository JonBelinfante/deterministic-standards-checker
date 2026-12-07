# python-kind: test
"""Interpolation references (F-2; decision 011).

Every form ENV-001 names is read, and nothing is expanded.
"""

from __future__ import annotations

import unittest

from composecheck.interpolation import references, whole_reference


class TheReferences(unittest.TestCase):
    def test_each_braced_form(self):
        cases = {
            "${A}": ("A", ""),
            "${A:-x}": ("A", ":-x"),
            "${A-x}": ("A", "-x"),
            "${A:?x}": ("A", ":?x"),
            "${A?x}": ("A", "?x"),
            "${A:+x}": ("A", ":+x"),
            "${A+x}": ("A", "+x"),
        }
        for text, (name, rest) in cases.items():
            with self.subTest(text=text):
                [ref] = references(text)
                self.assertEqual(ref.name, name)
                self.assertTrue(ref.braced and ref.valid)
                self.assertEqual(ref.operator + ref.word, rest)

    def test_bare_form(self):
        [ref] = references("$NAME")
        self.assertEqual(
            (ref.name, ref.braced, ref.valid), ("NAME", False, True)
        )

    def test_escaped_dollar_is_not_a_reference(self):
        self.assertEqual(references("$$HOME"), [])

    def test_unknown_operator_and_missing_brace_are_invalid(self):
        [unknown] = references("${VAR:unknown}")
        self.assertFalse(unknown.valid)
        [unclosed] = references("${VAR")
        self.assertFalse(unclosed.valid)

    def test_a_lone_dollar_is_not_a_reference(self):
        self.assertEqual(references("cost $ 5"), [])

    def test_positions_are_recorded(self):
        [ref] = references("ab${X}")
        self.assertEqual((ref.start, ref.end), (2, 6))

    def test_whole_reference_only_when_the_text_is_one_reference(self):
        self.assertIsNotNone(whole_reference("${PORT:-80}"))
        self.assertIsNone(whole_reference("x${PORT}"))
        self.assertIsNone(whole_reference("${A}${B}"))
        self.assertIsNone(whole_reference("$PORT"))
