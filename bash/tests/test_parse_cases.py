# python-kind: test
"""Test that the outline accepts and refuses what shfmt does.

PRS-001's meaning, frozen: what the outline accepts and where it reports
an error must equal shfmt's.

tests/data/parse_cases.txt was written from shfmt by `python3 -B -m
tools.parse_cases --freeze`, so shfmt is not needed to run this test.
Each line is: name, tab, `valid` or `line:col` of the error, tab, the
text.
"""
from pathlib import Path
import unittest

from bashcheck.outline.parser import parse
from bashcheck.outline.pieces import ParseError
from tests.helpers import DATA

# shfmt accepts these and the outline does not, because Bash does not
# either.
STRICTER_THAN_SHFMT = {
    "stray-else": "shfmt reads a lone `else` as a word; Bash rejects it"
}


def cases():
    """Read the frozen parse cases.

    Yields:
        Each case.
    """
    with open(str(Path(DATA, "parse_cases.txt")), encoding="utf-8") as handle:
        for line in handle:
            name, expected, text = line.rstrip("\n").split("\t")
            yield name, expected, text.encode("ascii").decode("unicode_escape")


class ParseAgreement(unittest.TestCase):
    def test_every_case(self):
        count = 0
        for name, expected, text in cases():
            count += 1
            try:
                parse(text)
                got = "valid"
            except ParseError as error:
                got = f"{error.line}:{error.col}"
            with self.subTest(case=name):
                if name in STRICTER_THAN_SHFMT:
                    self.assertEqual((expected, got), ("valid", "1:1"))
                else:
                    self.assertEqual(got, expected)
        self.assertGreaterEqual(count, 102)

    def test_the_differences_are_few_and_explained(self):
        self.assertEqual(set(STRICTER_THAN_SHFMT), {"stray-else"})

    def test_a_parse_error_names_the_line_and_column(self):
        with self.assertRaises(ParseError) as caught:
            parse("x=1\nif a; then\n  :\n")
        self.assertEqual((caught.exception.line, caught.exception.col), (2, 1))
        self.assertIn("2:1", str(caught.exception))
