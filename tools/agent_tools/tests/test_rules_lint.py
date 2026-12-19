# python-kind: test
"""Tests of rules_lint, on a fake repository."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import rules_lint
from tools.agent_tools.tests import fixtures

FILE = "python/pythoncheck/data/rules.json"
APPROVED = "python/docs/rules-approved.json"
DRAFT = "python/docs/candidates.json"
REGISTER = "python/docs/sources.json"
RULE = "PYT-DOC-001"


def _rule(**changes):
    rule = {"id": RULE, "family": "DOC", "stage": 1, "principles": ["P1"],
            "text": "Text.", "why": "Why.", "fix": "Fix.",
            "profiles": ["S"]}
    rule.update(changes)
    return rule


def _data(*rules, **changes):
    data = {
        "standard": {"name": "Python standard", "version": 2},
        "constitutionVersion": 1,
        "principles": [{"id": "P1", "name": "Fail predictably"},
                       {"id": "P2", "name": "Explicit over implicit"}],
        "rules": list(rules),
    }
    data.update(changes)
    return json.dumps(data)


class _Case(unittest.TestCase):
    def setUp(self):
        self.repo = fixtures.Repository(self, rules_lint)
        self.repo.write(
            "docs/deterministic-standards-constitution.md",
            "# Title\n\n## P1. Fail predictably\n\n"
            "## P2. Explicit over implicit\n",
        )

    def _problems(self, text, *options, name=FILE):
        self.repo.write(name, text)
        code, report, _ = self.repo.call("python", *options)
        self.assertEqual(code, 1 if report["problems"] else 0)
        return report["problems"]


class TheHeader(_Case):
    """The header of the file."""

    def test_a_good_file_has_no_problems(self):
        self.assertEqual(self._problems(_data(_rule())), [])

    def test_no_standard(self):
        self.assertEqual(self._problems(_data(standard=None)), [
            "header: the standard has no name",
            "header: the standard's version is not an integer",
        ])

    def test_no_constitution_version(self):
        self.assertEqual(self._problems(_data(constitutionVersion="1")), [
            "header: constitutionVersion is not an integer",
        ])

    def test_other_principles(self):
        self.assertEqual(self._problems(_data(principles=[])), [
            "header: the principles are not the constitution's",
        ])


class TheEntries(_Case):
    """Each check of one entry."""

    def _one(self, **changes):
        return self._problems(_data(_rule(**changes)))

    def test_the_prefix(self):
        self.assertEqual(self._one(id="BSH-DOC-001"), [
            "BSH-DOC-001: the id does not have the form PYT-FAMILY-NNN",
        ])

    def test_no_id(self):
        self.assertEqual(self._one(id=""), [
            "entry 1: the id does not have the form PYT-FAMILY-NNN",
        ])

    def test_the_family(self):
        self.assertEqual(self._one(family="CMT"), [
            f"{RULE}: family does not match the id",
        ])

    def test_the_stage(self):
        for stage in (0, 5, "1", True):
            self.assertEqual(self._one(stage=stage), [
                f"{RULE}: stage is not 1, 2, 3 or 4",
            ])

    def test_no_principle(self):
        for cited in ([], "P1"):
            self.assertEqual(self._one(principles=cited), [
                f"{RULE}: cites no principle",
            ])

    def test_an_unknown_principle(self):
        self.assertEqual(self._one(principles=["P1", "P9"]), [
            f"{RULE}: cites an unknown principle: P9",
        ])

    def test_each_of_the_words(self):
        for word in ("text", "why", "fix"):
            self.assertEqual(self._one(**{word: "  "}), [
                f"{RULE}: {word} is missing or empty",
            ])

    def test_an_unknown_key(self):
        self.assertEqual(self._one(severity="high"), [
            f"{RULE}: unknown key: severity",
        ])

    def test_a_repeated_id(self):
        self.assertEqual(self._problems(_data(_rule(), _rule())), [
            f"{RULE}: the id is used 2 times",
        ])

    def test_an_entry_that_is_not_an_object(self):
        self.assertEqual(self._problems(_data("rule")), [
            "entry 1: not an object",
        ])


class Approved(_Case):
    """The comparison with the approved rows."""

    def setUp(self):
        super().setUp()
        self.repo.write(APPROVED, _data(_rule()))

    def test_an_identical_row(self):
        self.assertEqual(self._problems(_data(_rule())), [])

    def test_a_changed_text(self):
        self.assertEqual(self._problems(_data(_rule(text="Easier."))), [
            f"{RULE}: differs from its row in rules-approved.json",
        ])

    def test_a_rule_that_was_never_approved(self):
        extra = _rule(id="PYT-DOC-002")
        self.assertEqual(self._problems(_data(_rule(), extra)), [
            "PYT-DOC-002: not in rules-approved.json",
        ])

    def test_an_approved_rule_need_not_be_built_yet(self):
        self.assertEqual(self._problems(_data()), [])

    def test_an_entry_that_is_not_an_object_is_reported_once(self):
        self.assertEqual(self._problems(_data(3)), ["entry 1: not an object"])


class AnotherCheckout(_Case):
    """Rule entries read from an agent's worktree."""

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tree = Path(folder.name).resolve()
        self.repo.write(FILE, _data(_rule()))
        self.repo.write(APPROVED, _data(_rule()))

    def _in_tree(self, name, text):
        path = self.tree / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_the_approved_rows_come_from_the_main_checkout(self):
        reworded = _data(_rule(text="Easier."))
        self._in_tree(FILE, reworded)
        self._in_tree(APPROVED, reworded)
        code, report, _ = self.repo.call("python", "--root", str(self.tree))
        self.assertEqual(code, 1)
        self.assertEqual(report["problems"], [
            f"{RULE}: differs from its row in rules-approved.json",
        ])


class Draft(_Case):
    """The extra checks of a candidate."""

    def setUp(self):
        super().setUp()
        self.repo.write(REGISTER, json.dumps({"sources": [{"id": "S1"}]}))

    def _one(self, **changes):
        text = _data(_rule(**changes))
        return self._problems(
            text, "--file", DRAFT, "--draft", "--register", REGISTER,
            name=DRAFT,
        )

    def test_a_source_that_is_not_registered(self):
        self.assertEqual(self._one(decidable=True, sources=["S1", "S9"]), [
            f"{RULE}: source not in the register: S9",
        ])

    def test_an_entry_that_is_not_an_object(self):
        self.assertEqual(
            self._problems(_data("x"), "--file", DRAFT, "--draft",
                           "--register", REGISTER, name=DRAFT),
            ["entry 1: not an object"],
        )

    def test_a_register_that_cannot_be_read(self):
        self.repo.write(REGISTER, "[]")
        self.repo.write(DRAFT, _data())
        code, _, err = self.repo.call(
            "python", "--file", DRAFT, "--draft", "--register", REGISTER
        )
        self.assertEqual(code, 3)
        self.assertIn("cannot read sources.json as a source register", err)

    def test_draft_needs_a_register(self):
        with (
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaisesRegex(SystemExit, "^2$"),
        ):
            rules_lint.main(["python", "--file", DRAFT, "--draft"])

    def test_a_good_candidate(self):
        self.assertEqual(self._one(decidable=True, sources=["S1"]), [])

    def test_decidable_is_needed(self):
        self.assertEqual(self._one(sources=["S1"]), [
            f"{RULE}: decidable is not true or false",
        ])

    def test_false_needs_a_reason(self):
        self.assertEqual(self._one(decidable=False, sources=["S1"]), [
            f"{RULE}: decidable is false and no reason is given",
        ])

    def test_false_with_a_reason(self):
        self.assertEqual(
            self._one(decidable=False, reason="Needs types.", sources=["S1"]),
            [],
        )

    def test_sources_are_needed(self):
        for sources in ([], "S1", [""]):
            self.assertEqual(self._one(decidable=True, sources=sources), [
                f"{RULE}: sources is not a list of source IDs",
            ])


class TheRefusals(_Case):
    """The inputs that are not checked at all."""

    def test_a_path_outside_the_repository(self):
        code, _, err = self.repo.call("python", "--file", "../x.json")
        self.assertEqual(code, 2)
        self.assertIn("outside the repository", err)

    def test_a_missing_file(self):
        code, _, err = self.repo.call("python")
        self.assertEqual(code, 3)
        self.assertIn("cannot read rules.json as JSON", err)

    def test_a_file_without_rules(self):
        self.repo.write(FILE, "[]")
        code, _, err = self.repo.call("python")
        self.assertEqual(code, 3)
        self.assertIn("has no list of rules", err)


class AsAProgram(unittest.TestCase):
    def test_it_runs_as_a_module(self):
        out = io.StringIO()
        argv = ["rules_lint", "python"]
        with (
            mock.patch("sys.argv", argv),
            contextlib.redirect_stdout(out),
            self.assertRaisesRegex(SystemExit, "^0$"),
        ):
            runpy.run_path(rules_lint.__file__, run_name="__main__")
        self.assertTrue(json.loads(out.getvalue())["passed"])
