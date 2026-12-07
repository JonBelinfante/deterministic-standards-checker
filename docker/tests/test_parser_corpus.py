# python-kind: test
"""The sample corpus through the parser, and random input through it.

See P1-6, M1 "it parses" and P1-8.
"""
from pathlib import Path
import random
import unittest

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.parser import parse

CORPUS = Path(__file__).resolve().parent.parent / "corpus"
FILES = sorted(CORPUS.rglob("*.Dockerfile"))
# The one corpus file whose point is that it cannot be read: a misspelt
# instruction.
UNREADABLE = {"F-PARSE-02-a-misspelt-instruction-rum.Dockerfile"}


PIECES = [
    "\\",
    "\n",
    "$(",
    ")",
    "`",
    "'",
    '"',
    "<<",
    "EOF",
    " && ",
    "|",
    ";",
    "\t",
    "#",
    "FROM ",
    "RUN ",
    "[",
    "]",
    "--",
    "=",
    "\r",
    "﻿",
    "\x00",
    "é",
    "{",
    "}",
    "(",
    "$((",
    "COPY ",
    "ONBUILD ",
    "HEALTHCHECK ",
]


def _mutated(rng, seeds):
    text = rng.choice(seeds)
    for _ in range(rng.randrange(1, 6)):
        cut = rng.randrange(len(text) + 1)
        text = text[:cut] + rng.choice(PIECES) + text[cut + rng.randrange(5):]
    return text


def _random_text(rng, seeds):
    kind = rng.randrange(3)
    if kind == 0:
        data = bytes(rng.randrange(256) for _ in range(rng.randrange(200)))
        return data.decode("utf-8", "replace")
    if kind == 1:
        return "".join(rng.choice(PIECES) for _ in range(rng.randrange(40)))
    return _mutated(rng, seeds)


class TheCorpus(unittest.TestCase):
    def test_the_corpus_is_all_there(self):
        self.assertEqual(len(FILES), 132)

    def _assert_parse(self, name, text):
        if name in UNREADABLE:
            with self.assertRaises(ParseError):
                parse(text)
        else:
            self.assertTrue(parse(text).instructions)

    def test_every_file_parses_except_the_one_that_cannot(self):
        for path in FILES:
            with self.subTest(file=path.name):
                self._assert_parse(
                    path.name, path.read_bytes().decode("utf-8")
                )

    def test_every_file_has_a_final_stage_when_it_has_a_from(self):
        for path in FILES:
            if path.name in UNREADABLE:
                continue
            tree = parse(path.read_bytes().decode("utf-8"))
            with self.subTest(file=path.name):
                if tree.stages:
                    self.assertEqual(
                        [stage.is_final for stage in tree.stages].count(True),
                        1,
                    )
                    self.assertTrue(tree.stages[-1].is_final)

    def test_the_parse_is_the_same_twice(self):
        for path in FILES[:20]:
            text = path.read_bytes().decode("utf-8")
            if path.name in UNREADABLE:
                continue
            self.assertEqual(parse(text), parse(text))


class TheRandomInput(unittest.TestCase):
    """Any text gives a tree or a ParseError.

    Any text gives a tree or a ParseError, never another exception
    (seeded, so the run is the same every time).
    """

    def test_ten_thousand_cases(self):
        rng = random.Random(20261121)
        seeds = [path.read_bytes().decode("utf-8") for path in FILES]
        for _ in range(10000):
            try:
                parse(_random_text(rng, seeds))
            except ParseError as error:
                self.assertGreaterEqual(error.line, 1)
