# python-kind: test
"""The family importer (T0-4): approved rows are copied unchanged."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import import_family

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"
SHIPPED = ROOT / "javacheck" / "data" / "rules.json"
ENCODING = "utf-8"
STAGES = {"STRUCT-009": 3, "LAY-003": 2, "LAY-004": 2, "NAME-009": 3}
STAGE_FOUR = ("CMT", "TYPE", "DOC", "CLS", "ANN", "SEC", "TEST")


def _approved() -> list[dict[str, object]]:
    return json.loads(APPROVED.read_text(encoding=ENCODING))["rules"]


def _families() -> list[str]:
    return list(dict.fromkeys(row["family"] for row in _approved()))


def _run(
    target: Path, *names: str
) -> tuple[int, str, list[dict[str, object]]]:
    # Import into a copy of the shipped file.
    #
    # Args:
    #     target: The copy; made from the shipped file if it is missing.
    #     *names: The names to import.
    #
    # Returns:
    #     The exit code, the message and the rules now in the copy.
    if not target.exists():
        # The copy starts with no rules, whatever families are shipped.
        shipped = json.loads(SHIPPED.read_text(encoding=ENCODING))
        shipped["rules"] = []
        target.write_text(
            json.dumps(shipped, indent=2) + "\n", encoding=ENCODING
        )
    error = io.StringIO()
    with contextlib.ExitStack() as stack:
        stack.enter_context(mock.patch.object(import_family, "RULES", target))
        stack.enter_context(mock.patch("sys.argv", ["import_family", *names]))
        stack.enter_context(contextlib.redirect_stderr(error))
        code = import_family.main()
    rules = json.loads(target.read_text(encoding=ENCODING))["rules"]
    return code, error.getvalue(), rules


class Base(unittest.TestCase):
    """A test with its own copy of `rules.json`."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.target = Path(folder.name) / "rules.json"


class TheFamilies(Base):
    """Each family is copied as approved."""

    def test_there_are_twenty_one(self):
        self.assertEqual(len(_families()), 21)

    def test_each_family_is_copied_unchanged(self):
        for family in _families():
            with self.subTest(family=family):
                self.target.unlink(missing_ok=True)
                code, _, rules = _run(self.target, family)
                self.assertEqual(code, 0)
                self.assertEqual(
                    rules,
                    [row for row in _approved() if row["family"] == family],
                )

    def test_every_family_together_gives_the_approved_file(self):
        code, _, rules = _run(self.target, *reversed(_families()))
        self.assertEqual(code, 0)
        self.assertEqual(rules, _approved())

    def test_the_stages_are_the_approved_ones(self):
        rules = _run(self.target, *_families())[2]
        stage = {
            rule["id"].removeprefix("JAV-"): rule["stage"] for rule in rules
        }
        for short, expected in STAGES.items():
            self.assertEqual(stage[short], expected)
        for rule in rules:
            if rule["family"] in STAGE_FOUR:
                self.assertEqual(rule["stage"], 4, rule["id"])


class OneRule(Base):
    """One rule, and the refusals."""

    def test_a_rule_is_copied_with_or_without_the_prefix(self):
        want = [row for row in _approved() if row["id"] == "JAV-DOC-001"]
        for name in ("DOC-001", "JAV-DOC-001"):
            self.target.unlink(missing_ok=True)
            code, _, rules = _run(self.target, name)
            self.assertEqual(code, 0)
            self.assertEqual(rules, want)

    def test_a_rule_replaces_its_old_row_and_keeps_the_order(self):
        _run(self.target, "DOC")
        data = json.loads(self.target.read_text(encoding=ENCODING))
        data["rules"][0]["text"] = "changed"
        self.target.write_text(json.dumps(data), encoding=ENCODING)
        rules = _run(self.target, "DOC-003", "DOC-001")[2]
        approved = [row for row in _approved() if row["family"] == "DOC"]
        self.assertEqual(rules, approved)

    def test_an_unknown_name_is_refused_and_nothing_is_written(self):
        code, message, rules = _run(self.target, "NOPE-001")
        self.assertEqual(code, 2)
        self.assertIn("no rule or family NOPE-001", message)
        self.assertEqual(rules, [])

    def test_a_missing_file_is_refused(self):
        error = io.StringIO()
        with contextlib.ExitStack() as stack:
            stack.enter_context(
                mock.patch.object(
                    import_family, "APPROVED", self.target.parent / "none.json"
                )
            )
            stack.enter_context(mock.patch("sys.argv", ["x", "DOC"]))
            stack.enter_context(contextlib.redirect_stderr(error))
            self.assertEqual(import_family.main(), 2)


class TheLayout(unittest.TestCase):
    def test_the_shipped_file_is_in_the_layout_of_the_dump(self):
        text = SHIPPED.read_text(encoding=ENCODING)
        data = json.loads(text)
        self.assertEqual(import_family.dump(data), text)
        empty = {**data, "rules": []}
        self.assertIn('"rules": []', import_family.dump(empty))
