# python-kind: test
"""The skills of the plugin teach what the standard says.

The examples they hold conform to every rule, they are the reference
files, every rule they name exists, and every family is named.
"""

import io
from pathlib import Path
import re
import tempfile
import unittest

from javacheck import catalogue, cli, standard

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugin" / "skills"
COMFORT = ROOT / "testdata" / "comfort"
FOLDER = "com/example/comfort/"
STANDARD_SKILL = "java-standard"
CHECK_SKILL = "java-check"
PREFIX = "JAV-"
RULE_NAME = re.compile(r"\b[A-Z]+-\d{3}\b")
BLOCK = re.compile(r"```java\n(.*?)```", re.DOTALL)
ENCODING = "utf-8"
EXAMPLES = ("ReportRunner.java", "OrderPricer.java", "OrderPricerTest.java")


def skill_text(skill: str) -> str:
    """Read one skill.

    Args:
        skill: The name of the skill.

    Returns:
        The text of its `SKILL.md`.
    """
    return (SKILLS / skill / "SKILL.md").read_text(encoding=ENCODING)


def check(root: Path, names: list[str]) -> tuple[int, str]:
    """Run the checker on files, as the command line does.

    Args:
        root: The source root.
        names: The files, relative to the root.

    Returns:
        The exit code and what the checker printed.
    """
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(["check", "--root", str(root), *names], out=out, err=err)
    return code, out.getvalue() + err.getvalue()


class TheExamples(unittest.TestCase):
    def test_the_skill_teaches_an_application_a_library_and_a_test(self):
        blocks = BLOCK.findall(skill_text(STANDARD_SKILL))
        self.assertEqual(len(blocks), len(EXAMPLES))

    def test_each_example_is_a_reference_file(self):
        blocks = BLOCK.findall(skill_text(STANDARD_SKILL))
        for name, block in zip(EXAMPLES, blocks, strict=True):
            with self.subTest(example=name):
                reference = (COMFORT / FOLDER / name).read_text(
                    encoding=ENCODING
                )
                self.assertEqual(block, reference)

    def test_each_example_conforms_to_every_rule(self):
        blocks = BLOCK.findall(skill_text(STANDARD_SKILL))
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, block in zip(EXAMPLES, blocks, strict=True):
                target = root / FOLDER / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(block.encode(ENCODING))
            for name in EXAMPLES:
                with self.subTest(example=name):
                    code, text = check(root, [FOLDER + name])
                    self.assertEqual(code, 0, text)


class TheRules(unittest.TestCase):
    def test_every_rule_the_skills_name_exists(self):
        data = catalogue.Catalogue.load()
        known = {rule.id.removeprefix(PREFIX) for rule in data.rules}
        families = {rule.family for rule in data.rules}
        for skill in (STANDARD_SKILL, CHECK_SKILL):
            names = set(RULE_NAME.findall(skill_text(skill)))
            rules = [
                name
                for name in sorted(names)
                if name.split("-")[0] in families
            ]
            self.assertTrue(rules, skill)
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
        for key, number in sorted(standard.THRESHOLDS.items()):
            with self.subTest(number=key):
                self.assertIn(str(number), text)

    def test_the_skill_states_the_number_of_rules(self):
        count = len(catalogue.Catalogue.load().rules)
        self.assertIn(f"{count} rules", skill_text(STANDARD_SKILL))

    def test_the_check_skill_names_the_exit_codes_and_the_stages(self):
        text = skill_text(CHECK_SKILL)
        for words in (
            "Exit code 0",
            "**Stage 1",
            "**Stage 2",
            "**Stage 3",
            "**Stage 4",
        ):
            self.assertIn(words, text)
