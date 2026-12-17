# python-kind: test
"""Each list in `standard` is the list that its rule text quotes.

The words expected in a text are built from the constant, so the test
fails when either the list or the text changes alone.
"""

import json
from pathlib import Path
import unittest

from markdowncheck import standard

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"

NUMBER_WORDS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
}
FENCE_WORDS = {"`": "backticks", "~": "tildes"}
PADDING_WORDS = {" ": "spaces", "\t": "tabs"}


def _texts() -> dict[str, str]:
    data = json.loads(APPROVED.read_text(encoding="utf-8"))
    return {rule["id"]: rule["text"] for rule in data["rules"]}


def _levels() -> str:
    levels = standard.HEADING_LEVELS
    low = NUMBER_WORDS[levels[0]]
    high = NUMBER_WORDS[levels[-1]]
    return f"written with {low} to {high} `#` characters"


def _fence() -> str:
    word = FENCE_WORDS[standard.FENCE_CHARACTER]
    return f"Every code block is fenced with {word}."


def _schemes() -> str:
    quoted = " or ".join(f"`{one}`" for one in standard.URL_SCHEMES)
    return f"No bare URL: {quoted}, in any letter case,"


def _rows() -> list[tuple[str, str, str]]:
    separator = f"`{standard.DELIMITER_SEPARATOR}`"
    dash = f"`{standard.DELIMITER_DASH}`"
    alignment = f"`{standard.DELIMITER_ALIGNMENT}`"
    padding = " or ".join(
        PADDING_WORDS[one] for one in standard.DELIMITER_PADDING
    )
    return [
        ("HEADING_LEVELS", "MKD-DIALECT-001", _levels()),
        ("FENCE_CHARACTER", "MKD-DIALECT-002", _fence()),
        (
            "DELIMITER_SEPARATOR",
            "MKD-DIALECT-005",
            f"whose cells, separated by {separator},",
        ),
        (
            "DELIMITER_DASH",
            "MKD-DIALECT-005",
            f"are each one or more {dash} with",
        ),
        (
            "DELIMITER_ALIGNMENT",
            "MKD-DIALECT-005",
            f"with an optional {alignment} at either end",
        ),
        (
            "DELIMITER_PADDING",
            "MKD-DIALECT-005",
            f"and optional {padding} around,",
        ),
        (
            "BULLET_MARKER",
            "MKD-BODY-002",
            f"uses `{standard.BULLET_MARKER}` as its marker",
        ),
        ("URL_SCHEMES", "MKD-BODY-004", _schemes()),
    ]


class TheHouseLists(unittest.TestCase):
    def test_each_list_appears_in_its_rule_text(self):
        texts = _texts()
        for name, rule, words in _rows():
            with self.subTest(name=name):
                self.assertIn(words, texts[rule])

    def test_every_list_is_compared_with_a_text(self):
        compared = sorted(name for name, _, _ in _rows())
        self.assertEqual(compared, sorted(standard.__all__))

    def test_the_heading_levels_have_no_gap(self):
        levels = standard.HEADING_LEVELS
        whole = tuple(range(levels[0], levels[-1] + 1))
        self.assertEqual(levels, whole)
