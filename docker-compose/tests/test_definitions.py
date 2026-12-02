# python-kind: test
"""Definitions and references (F-6).

It covers the forms the golden samples do not: list-form labels,
long-form secret references, the implicit `default` network, and
anonymous volumes.
"""

from __future__ import annotations

import unittest

from composecheck.definitions import references
from composecheck.rules.resources import Network001, Network003, Volume001
from composecheck.sources import SourceFile
from composecheck.yaml.parser import parse


def run(rule, text, kind="complete"):
    tree = parse(text.encode("utf-8")).tree
    return [
        (f.line, f.column) for f
        in rule.check(SourceFile("a.yaml", text.encode(), kind, tree)).findings
    ]


class TheDefinitions(unittest.TestCase):
    def test_a_reserved_label_in_list_form_is_reported(self):
        text = (
            "services:\n  web:\n    image: nginx\nnetworks:\n  net:\n    "
            "labels:\n      - com.docker.compose.x=y\n"
        )
        self.assertEqual(run(Network003(), text), [(7, 9)])

    def test_the_default_network_need_not_be_defined(self):
        text = (
            "services:\n  web:\n    image: nginx\n    networks:\n      - "
            "default\n"
        )
        self.assertEqual(run(Network001(), text), [])

    def test_long_form_secret_and_anonymous_volume_references(self):
        text = (
            "services:\n  web:\n    image: nginx\n    volumes:\n      - "
            "/var/cache\n"
                "    secrets:\n      - source: api-key\n        target: key\n")
        names = [
            name for service in [parse(text.encode()).tree] for name,
            _ in references(service, "secrets")
        ]
        self.assertEqual(names, ["api-key"])
        self.assertEqual(references(parse(text.encode()).tree, "volumes"), [])

    def test_an_anonymous_volume_is_not_a_named_volume(self):
        text = (
            "services:\n  web:\n    image: nginx\n    volumes:\n      - "
            "/var/cache\n"
        )
        self.assertEqual(run(Volume001(), text), [])
