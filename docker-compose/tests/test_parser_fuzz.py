# python-kind: test
"""Random input through the YAML parser (test strategy section 13).

Any bytes or text give a tree or a ParseError and never another
exception: any other exception would become exit 3, which is a checker
fault and not a finding. The cases are seeded, so the run is the same
every time.
"""

from __future__ import annotations

from pathlib import Path
import random
import unittest

from composecheck.yaml.errors import ParseError
from composecheck.yaml.parser import parse

TESTDATA = Path(__file__).resolve().parent.parent / "testdata"
FILES = sorted(
    TESTDATA.glob("golden/**/*.yaml")
) + sorted(TESTDATA.glob("comfort/*.yaml"))
PIECES = [
    ": ",
    "- ",
    "  ",
    "\n",
    "\t",
    "\r",
    "\r\n",
    "&a ",
    "*a",
    "<<: ",
    "---",
    "...",
    "|",
    ">",
    "|-",
    ">+",
    "'",
    '"',
    "#",
    "[",
    "]",
          "{",
          "}",
          ",",
          "? ",
          "!tag ",
          "!!str ",
          "%YAML 1.2\n",
          "key:",
          "${VAR}",
          "$$",
          "${",
          "﻿",
          "\x00",
          "\x1b",
          "é",
          "🙂",
          "services:\n  web:\n",
          "  image: x\n",
          "ports:\n",
          "- \"80:80\"\n",
          "environment:\n",
          "a: b\n",
          "\\",
          "~",
          "null",
          "0x1F"
      ]


# seeded cases of each kind: enough to find a crash, few enough for the
# traced coverage run
CASES = 600


def _attempt(data):
    # Parse the input. A ParseError is a finding of the checker; any
    # other exception is the failure this test looks for.
    try:
        return parse(data)
    except ParseError:
        return None


def _patched(rng, text):
    # The text with up to five stretches cut out and pieces put in.
    for _ in range(rng.randrange(1, 6)):
        cut = rng.randrange(len(text) + 1)
        end = cut + rng.randrange(8)
        text = "".join((text[:cut], rng.choice(PIECES), text[end:]))
    return text


class TheSeeds(unittest.TestCase):
    def test_there_are_files_to_mutate(self):
        self.assertGreaterEqual(len(FILES), 100)


class TheRandomInput(unittest.TestCase):
    def test_random_bytes_give_a_tree_or_a_parse_error(self):
        rng = random.Random(20261129)
        for _ in range(CASES):
            _attempt(
                bytes(rng.randrange(256) for _ in range(rng.randrange(300)))
            )

    def test_random_pieces_of_yaml_give_a_tree_or_a_parse_error(self):
        rng = random.Random(20261130)
        for _ in range(CASES):
            _attempt(
                "".join(rng.choice(PIECES) for _ in range(rng.randrange(60)))
            )

    def test_a_cut_and_patched_file_gives_a_tree_or_error(self):
        rng = random.Random(20261201)
        # some samples are invalid UTF-8 on purpose
        seeds = [
            path.read_bytes().decode("utf-8", "replace") for path in FILES
        ]
        for _ in range(CASES):
            _attempt(_patched(rng, rng.choice(seeds)))

    def test_a_file_cut_short_anywhere_gives_a_tree_or_error(self):
        text = (
            TESTDATA / "comfort" / "small.yaml"
        ).read_text(encoding="utf-8")
        for cut in range(len(text) + 1):
            _attempt(text[:cut])

    def test_deep_and_long_input_gives_a_tree_or_a_parse_error(self):
        for depth in (10, 63, 64, 65, 200):
            _attempt("".join("  " * level + "a:\n" for level in range(depth)))
            _attempt("[" * depth + "]" * depth)
            _attempt("{" + "a: {" * depth + "}" * (depth + 1))
        _attempt("a: " + "x" * 20000 + "\n")
        _attempt("- " * 5000)


class TheSameInput(unittest.TestCase):
    def test_the_same_input_gives_the_same_tree_twice(self):
        rng = random.Random(20261202)
        for _ in range(200):
            text = "".join(
                rng.choice(PIECES) for _ in range(rng.randrange(40))
            )
            first, second = _attempt(text), _attempt(text)
            self.assertEqual(first, second)
