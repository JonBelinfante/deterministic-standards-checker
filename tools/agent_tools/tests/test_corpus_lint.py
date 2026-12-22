# python-kind: test
"""Tests of corpus_lint."""

from __future__ import annotations

import contextlib
import io
import json
import runpy
import sys
import unittest
from unittest import mock

from tools.agent_tools import common, corpus_lint
from tools.agent_tools.tests import fixtures

RULE = "TOY-LAY-001"
GOOD = "good/a.toy"
BREAKS = "failures/b.toy"
NEAR = "near-miss/c.toy"
DECLARED = "# toy-kind: script\n"
INTENT = "toy/corpus/intent.json"
ENTRIES = [
    {"path": GOOD, "set": "good"},
    {"path": BREAKS, "set": "failures", "rule": RULE},
    {"path": NEAR, "set": "near-miss", "rule": RULE},
]


class _Corpus(unittest.TestCase):
    kind = "# toy-kind:"

    def setUp(self):
        self.repo = fixtures.Repository(self, corpus_lint)
        flavour = common.Flavour(
            "toy", "toy", "toycheck", "python3.12", "TOY-", ".toy", True,
            ("profiles",), self.kind,
        )
        patcher = mock.patch.object(
            common, "load_flavours", return_value={"toy": flavour}
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.repo.write(
            "toy/docs/rules-approved.json",
            json.dumps({"rules": [{"id": RULE}]}),
        )
        for name in (GOOD, BREAKS, NEAR):
            self.repo.write(f"toy/corpus/{name}", DECLARED)
        self._intend(ENTRIES)

    def _intend(self, entries: list[dict[str, str]]) -> None:
        self.repo.write(INTENT, json.dumps({"files": entries}))

    def _problems(self) -> list[str]:
        code, report, _ = self.repo.call("toy")
        self.assertEqual(code, 0 if report["passed"] else 1)
        return report["problems"]


class TheChecks(_Corpus):
    """Each thing that corpus_lint reports."""

    def test_a_corpus_that_agrees_passes(self):
        self.assertEqual(self._problems(), [])

    def test_a_file_that_is_not_listed(self):
        self.repo.write("toy/corpus/poor/d.toy", DECLARED)
        self.assertEqual(self._problems(), ["poor/d.toy: not in intent.json"])

    def test_an_entry_with_no_file(self):
        self._intend([*ENTRIES, {"path": "legacy/e.toy", "set": "legacy"}])
        self.assertIn("no such file", self._problems()[0])

    def test_a_file_listed_twice(self):
        self._intend([*ENTRIES, ENTRIES[0]])
        self.assertEqual(self._problems(), [f"{GOOD}: in intent.json 2 times"])

    def test_a_set_that_is_not_one_of_the_five(self):
        self._intend([{"path": GOOD, "set": "nice"}, *ENTRIES[1:]])
        self.assertIn("'nice' is not one of", self._problems()[0])

    def test_a_near_miss_that_names_no_rule(self):
        self._intend([*ENTRIES[:2], {"path": NEAR, "set": "near-miss"}])
        self.assertIn("None is not one", self._problems()[0])

    def test_a_rule_that_is_not_approved(self):
        wrong = {"path": NEAR, "set": "near-miss", "rule": "TOY-LAY-999"}
        self._intend([*ENTRIES[:2], wrong])
        self.assertIn("TOY-LAY-999", self._problems()[0])

    def test_a_rule_with_no_failing_file(self):
        changed = {"path": BREAKS, "set": "poor"}
        self._intend([ENTRIES[0], changed, ENTRIES[2]])
        self.assertEqual(
            self._problems(), [f"{RULE}: no failing file breaks this rule"]
        )

    def test_a_file_with_no_declaration(self):
        self.repo.write(f"toy/corpus/{GOOD}", "one\ntwo\n" + DECLARED)
        self.assertIn("no `# toy-kind:` line", self._problems()[0])

    def test_an_entry_that_declares_no_kind_is_exempt(self):
        self.repo.write(f"toy/corpus/{GOOD}", "no kind here\n")
        self._intend([{**ENTRIES[0], "declares_kind": False}, *ENTRIES[1:]])
        self.assertEqual(self._problems(), [])

    def test_a_file_without_the_field_and_without_a_kind_is_reported(self):
        self.repo.write(f"toy/corpus/{GOOD}", "no kind here\n")
        self.assertIn("no `# toy-kind:` line", self._problems()[0])

    def test_only_false_exempts_a_file(self):
        self.repo.write(f"toy/corpus/{GOOD}", "no kind here\n")
        self._intend([{**ENTRIES[0], "declares_kind": True}, *ENTRIES[1:]])
        self.assertIn("no `# toy-kind:` line", self._problems()[0])

    def test_a_declaration_after_a_shebang(self):
        self.repo.write(f"toy/corpus/{GOOD}", "#!/bin/toy\n" + DECLARED)
        self.assertEqual(self._problems(), [])


class AFlavourWithNoDeclaration(_Corpus):
    """A flavour whose files do not declare a kind."""

    kind = ""

    def test_no_line_is_asked_for(self):
        self.repo.write(f"toy/corpus/{GOOD}", "anything\n")
        self.assertEqual(self._problems(), [])


class TheRefusals(_Corpus):
    """An intent file that cannot be used."""

    def _refused(self) -> str:
        code, report, messages = self.repo.call("toy")
        self.assertEqual((code, report), (2, None))
        return messages

    def test_no_intent_file(self):
        (self.repo.root / INTENT).unlink()
        self.assertIn("cannot read intent.json", self._refused())

    def test_an_intent_file_that_is_not_json(self):
        self.repo.write(INTENT, "{")
        self.assertIn("cannot read intent.json", self._refused())

    def test_an_intent_file_in_the_wrong_form(self):
        for text in ("[]", "{}", '{"files": ["a"]}'):
            with self.subTest(text=text):
                self.repo.write(INTENT, text)
                self.assertIn("must hold", self._refused())


class TheScript(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        argv = ["corpus_lint", "--help"]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as raised,
        ):
            runpy.run_path(corpus_lint.__file__, run_name="__main__")
        self.assertEqual(raised.exception.code, 0)
