# python-kind: test
"""Branches that were inside one expression before the code was split."""

from __future__ import annotations

import unittest

from composecheck.definitions import references
from composecheck.rules.resources import Volume005
from composecheck.rules.service import Service003
from composecheck.schema.keywords.base import Context
from composecheck.schema.keywords.combinators import AnyOfKeyword
from composecheck.sensitive import words_of
from composecheck.yaml.errors import ParseError
from composecheck.yaml.parser import parse
from composecheck.yaml.tree import Scalar
from tests.test_opaque_environment import source_of


def _tree(text):
    return parse(text.encode("utf-8")).tree


class TheSplitBranches(unittest.TestCase):
    def test_a_long_volume_with_no_source_names_nothing(self):
        text = "services:\n  web:\n    volumes:\n      - type: volume\n"
        self.assertEqual(references(_tree(text), "volumes"), [])

    def test_a_bind_mount_with_no_source_is_not_judged(self):
        text = "services:\n  web:\n    volumes:\n      - type: bind\n"
        self.assertEqual(Volume005().check(source_of(text)).findings, [])

    def test_a_container_name_that_is_not_a_scalar_is_reported(self):
        text = "services:\n  web:\n    container_name: [a]\n"
        [finding] = Service003().check(source_of(text)).findings
        self.assertIn("`container_name` must start", finding.detail)

    def test_a_bare_reference_matches_any_of_the_forms(self):
        node = Scalar(1, 1, "${A}")
        found = AnyOfKeyword().check(node, {"anyOf": []}, "", None)
        self.assertEqual(found, [])

    def test_a_hash_against_a_value_is_not_a_comment_in_a_flow(self):
        with self.assertRaises(ParseError):
            parse(b'a: ["x"#]\n')

    def test_a_list_item_that_is_not_a_scalar_gives_no_words(self):
        command = _tree("a: [[b], c]\n").get("a")
        self.assertEqual([word for word, _ in words_of(command)], ["c"])

    def test_the_methods_a_keyword_asks_for_give_nothing_themselves(self):
        self.assertIsNone(Context.validate(None, None, {}))
        self.assertIsNone(Context.is_valid(None, None, {}))
        self.assertIsNone(Context.resolve(None, ""))
        self.assertIsNone(Context.evaluated(None, None, {}))
