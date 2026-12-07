# python-kind: test
"""The skills of the plugin teach what the standard says.

The examples they hold conform to every rule, they are the reference
files, every rule they name exists, and every family is named.
"""

from pathlib import Path
import re
import unittest

from pythoncheck import catalogue, standard
from pythoncheck.rules import registry
from pythoncheck.sources import Source
from pythoncheck.syntax import parse

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugin" / "skills"
COMFORT = ROOT / "testdata" / "comfort"
STANDARD_SKILL = "python-standard"
CHECK_SKILL = "python-check"
RULE_NAME = re.compile(r"\b[A-Z]+-\d{3}\b")
BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)
ENCODING = "utf-8"
EXAMPLES = ("line_report.py", "text_stats.py")


def skill_text(skill: str) -> str:
    """Read one skill.

    Args:
        skill: The name of the skill.

    Returns:
        The text of its `SKILL.md`.
    """
    return (SKILLS / skill / "SKILL.md").read_text(encoding=ENCODING)


class TheExamples(unittest.TestCase):
    def test_the_skill_teaches_a_script_and_a_library(self):
        blocks = BLOCK.findall(skill_text(STANDARD_SKILL))
        self.assertEqual(len(blocks), len(EXAMPLES))

    def test_each_example_is_a_reference_file(self):
        blocks = BLOCK.findall(skill_text(STANDARD_SKILL))
        for name, block in zip(EXAMPLES, blocks, strict=True):
            with self.subTest(example=name):
                reference = (COMFORT / name).read_text(encoding=ENCODING)
                self.assertEqual(block, reference)

    def test_each_example_conforms_to_every_rule(self):
        blocks = BLOCK.findall(skill_text(STANDARD_SKILL))
        for name, block in zip(EXAMPLES, blocks, strict=True):
            raw = block.encode(ENCODING)
            source = Source(name, raw, parse.parse(raw))
            for rule in registry.all_rules():
                with self.subTest(example=name, rule=rule.rule_id):
                    self.assertEqual(rule.check(source).findings, ())


class TheRules(unittest.TestCase):
    def test_every_rule_the_skills_name_exists(self):
        data = catalogue.Catalogue.load()
        known = {rule.id.removeprefix("PYT-") for rule in data.rules}
        families = {rule.family for rule in data.rules}
        for skill in (STANDARD_SKILL, CHECK_SKILL):
            names = set(RULE_NAME.findall(skill_text(skill)))
            rules = [name for name in sorted(names)
                     if name.split("-")[0] in families]
            for name in rules:
                with self.subTest(skill=skill, rule=name):
                    self.assertIn(name, known)

    def test_the_skill_names_every_family_of_the_standard(self):
        families = {rule.family for rule in catalogue.Catalogue.load().rules}
        text = skill_text(STANDARD_SKILL)
        for family in sorted(families):
            with self.subTest(family=family):
                self.assertIn(f"| {family} |", text)

    def test_the_fixed_numbers_are_the_standards(self):
        text = skill_text(STANDARD_SKILL)
        for number in (standard.THRESHOLDS["complexity"],
                       standard.THRESHOLDS["file lines"],
                       standard.THRESHOLDS["function lines"],
                       standard.THRESHOLDS["parameters"],
                       standard.THRESHOLDS["nesting"],
                       standard.THRESHOLDS["returns"],
                       standard.THRESHOLDS["pattern length"],
                       standard.THRESHOLDS["code line"],
                       standard.THRESHOLDS["comment line"]):
            with self.subTest(number=number):
                self.assertIn(str(number), text)

    def test_the_check_skill_names_the_exit_codes_and_the_stages(self):
        text = skill_text(CHECK_SKILL)
        for words in ("Exit code 0", "Stage 1", "Stage 2", "Stage 3",
                      "Stage 4"):
            self.assertIn(words.replace("Stage", "**Stage"), text)
