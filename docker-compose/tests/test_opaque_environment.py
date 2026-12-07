# python-kind: test
"""An environment the checker cannot see is reported.

An alias or a merge key is reported by the rules that judge the
environment, not passed silently (PRD AC6; test strategy section 9). The
file keeps its STRUCT-007 finding as well.
"""

from __future__ import annotations

import unittest

from composecheck.rules.environment import (
    Env002,
    Env004,
    Secret005,
    Secret006,
)
from composecheck.rules.ports import Env005
from composecheck.sources import SourceFile
from composecheck.yaml.parser import parse

ANCHORED = (
    "# compose-kind: complete\n"
    "x-pg-env: &pg-env\n"
    "  POSTGRES_PASSWORD: postgres\n"
    "  POSTGRES_USER: postgres\n"
    "services:\n"
    "  pg:\n"
    "    image: postgres:16\n"
    "    environment: *pg-env\n"
)
MERGED = (
    "# compose-kind: complete\n"
    "x-pg-env: &pg-env\n"
    "  POSTGRES_PASSWORD: postgres\n"
    "services:\n"
    "  pg:\n"
    "    image: postgres:16\n"
    "    environment:\n"
    "      <<: *pg-env\n"
    "      STANDBY_NAME: standby1\n"
)


def source_of(text: str) -> SourceFile:
    """Make a source from a text, as a complete file.

    Args:
        text: The text.

    Returns:
        The parsed source.
    """
    raw = text.encode("utf-8")
    document = parse(raw)
    return SourceFile(
        "a.yaml", raw, "complete", document.tree, None, document.marks
    )


class TheOpaqueEnvironment(unittest.TestCase):
    def test_an_aliased_environment_is_reported_by_each_rule(self):
        for rule in (Env002(), Env004(), Env005(), Secret005(), Secret006()):
            with self.subTest(rule=rule.rule_id):
                details = [
                    item.detail for item
                    in rule.check(source_of(ANCHORED)).findings
                ]
                self.assertEqual(
                    details,
                    [
                        "`environment:` is an alias; write its values out so "
                        "they can be judged"
                    ]
                )

    def test_a_merge_key_is_reported_by_each_environment_rule(self):
        for rule in (Env002(), Env005(), Secret005(), Secret006()):
            with self.subTest(rule=rule.rule_id):
                details = [
                    item.detail for item
                    in rule.check(source_of(MERGED)).findings
                ]
                self.assertIn(
                    "the merge key `<<` hides values from the checker; write "
                    "them out",
                    details
                )

    def test_a_written_out_environment_is_not_reported_as_opaque(self):
        text = (
            "# compose-kind: complete\nservices:\n  pg:\n    image: "
            "postgres:16\n"
                "    environment:\n      POSTGRES_USER: ${PG_USER:?set "
                "PG_USER}\n"
            )
        self.assertEqual(Secret006().check(source_of(text)).findings, [])
