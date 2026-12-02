# python-kind: test
"""The plugin's skills are effective.

The examples they teach conform, and every rule they name exists.
"""
import re
import unittest
from pathlib import Path

from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.rules.registry import RULES
from dockerfilecheck.sources import SourceFile, parsed

SKILLS = Path(__file__).resolve().parent.parent / "plugin" / "skills"


class TheSkills(unittest.TestCase):
    def text(self, skill):
        return (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")

    def examples(self):
        found = []
        for skill in ("dockerfile-standard", "dockerfile-check"):
            found += re.findall(
                r"```dockerfile\n(.*?)```", self.text(skill), re.S
            )
        return found

    def test_the_skills_teach_complete_examples(self):
        self.assertEqual(len(self.examples()), 2)

    def test_every_example_of_the_skills_conforms_to_every_rule(self):
        for index, block in enumerate(self.examples()):
            raw = block.encode("utf-8")
            tree, error = parsed(raw)
            source = SourceFile(f"example{index}.Dockerfile", raw, tree, error)
            for rule_class in RULES:
                with self.subTest(example=index, rule=rule_class.rule_id):
                    self.assertEqual(rule_class().check(source).findings, [])

    def test_every_rule_the_skills_name_exists(self):
        known = {
            rule.id.replace("DKF-", "") for rule in Catalogue.load().rules
        }
        families = (
            "STRUCT|BASE|STAGE|USER|CMD|PKG|COPY|LAYER|RUN|SEC|HLTH|LABEL|ENV|"
            "MODE|MISC"
        )
        for skill in ("dockerfile-standard", "dockerfile-check"):
            for name in set(
                re.findall(
                    r"\b(?:" + families + r")-\d{3}\b", self.text(skill)
                )
            ):
                self.assertIn(name, known, f"{skill} names {name}")

    def test_the_secret_rules_are_taught(self):
        text = self.text("dockerfile-standard")
        for name in ("SEC-001", "SEC-006"):
            self.assertIn(name, text)

    def test_the_simple_shell_limit_is_the_standards(self):
        from dockerfilecheck.standard import COMMAND_LIMIT
        self.assertIn(
            f"at most {'five' if COMMAND_LIMIT == 5 else COMMAND_LIMIT} "
            "commands",
            self.text("dockerfile-standard"),
        )

    def test_the_skills_name_every_family_of_the_standard(self):
        families = {rule.family for rule in Catalogue.load().rules}
        text = self.text("dockerfile-standard")
        for family in families:
            self.assertIn(family, text)


if __name__ == "__main__":
    unittest.main()
