# python-kind: test
"""The plugin's skills are effective.

The example they teach conforms, and every rule they name exists.
"""

from __future__ import annotations

from pathlib import Path
import re
import unittest

from composecheck.catalogue import Catalogue
from composecheck.rules.registry import RULES
from composecheck.sources import SourceFile
from composecheck.yaml.parser import parse

SKILLS = Path(__file__).resolve().parent.parent / "plugin" / "skills"


class TheSkills(unittest.TestCase):
    def text(self, skill):
        return (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")

    def test_the_secrets_example_conforms_to_every_rule(self):
        block = re.search(
            r"```yaml\n(.*?)```", self.text("compose-standard"), re.S
        ).group(1)
        block = re.sub(r"\s+#.*", "", block)
        raw = ("# compose-kind: complete\n" + block).encode("utf-8")
        document = parse(raw)
        source = SourceFile(
            "example.yaml",
            raw,
            "complete",
            document.tree,
            None,
            document.marks
        )
        for rule_class in RULES:
            with self.subTest(rule=rule_class.rule_id):
                self.assertEqual(rule_class().check(source).findings, [])

    def test_every_rule_the_skills_name_exists(self):
        known = {
            rule.id.replace("CMP-", "") for rule in Catalogue.load().rules
        }
        for skill in ("compose-standard", "compose-check"):
            for name in set(
                re.findall(
                    r"\b(?:STRUCT|LAYOUT|SERVICE|NETWORK|VOLUME|SECRET|CONFIG|"
                    r"NAMING|ENV)-\d{3}\b",
                    self.text(skill)
                )
            ):
                self.assertIn(name, known, f"{skill} names {name}")

    def test_the_secret_rules_are_taught(self):
        text = self.text("compose-standard")
        for name in ("SECRET-005", "SECRET-007", "SECRET-008"):
            self.assertIn(name, text)
