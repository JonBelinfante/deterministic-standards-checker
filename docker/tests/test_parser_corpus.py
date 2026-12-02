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


class TheCorpus(unittest.TestCase):
    def test_the_corpus_is_all_there(self):
        self.assertEqual(len(FILES), 132)

    def test_every_file_parses_except_the_one_that_cannot(self):
        for path in FILES:
            text = path.read_bytes().decode("utf-8")
            with self.subTest(file=path.name):
                if path.name in UNREADABLE:
                    with self.assertRaises(ParseError):
                        parse(text)
                else:
                    self.assertTrue(parse(text).instructions)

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
        pieces = [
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
        for _ in range(10000):
            kind = rng.randrange(3)
            if kind == 0:
                text = bytes(
                    rng.randrange(256) for _ in range(rng.randrange(200))
                ).decode("utf-8", "replace")
            elif kind == 1:
                text = "".join(
                    rng.choice(pieces) for _ in range(rng.randrange(40))
                )
            else:
                text = rng.choice(seeds)
                for _ in range(rng.randrange(1, 6)):
                    cut = rng.randrange(len(text) + 1)
                    text = text[:cut] + rng.choice(pieces) + text[
                        cut + rng.randrange(5):
                    ]
            try:
                parse(text)
            except ParseError:
                pass
