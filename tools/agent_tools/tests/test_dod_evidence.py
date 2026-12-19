# python-kind: test
"""Tests of dod_evidence, with fakes for the gates and the commands."""

from __future__ import annotations

import contextlib
import io
import json
import runpy
import sys
import unittest
from unittest import mock

from tools.agent_tools import common, dod_evidence, gate
from tools.agent_tools.tests import fixtures

DOCUMENT = "toy/docs/definition-of-done.md"
HEAD = "| ID | Evidence | Status |\n|---|---|---|\n"


def _stopped_gate(_argv: list[str]) -> int:
    gates = [{"gate": "test", "ran": False, "problem": "timed out"}]
    print(json.dumps({"gates": gates}))
    return 3


def _fake_gate(argv: list[str]) -> int:
    name = argv[1]
    passed = name != "branch"
    print(json.dumps({"gates": [{"gate": name, "passed": passed}]}))
    return 0 if passed else 1


class _Toy(unittest.TestCase):
    def setUp(self):
        self.repo = fixtures.Repository(self, dod_evidence)
        flavour = common.Flavour(
            "toy", "toy", "toycheck", "python3.12", "TOY-", ".toy", True, (),
        )
        self._patch(common, "load_flavours", return_value={"toy": flavour})
        self.gate = self._patch(gate, "main", side_effect=_fake_gate)
        self.run_ = self._patch(common, "run", return_value=common.Done(0, ""))
        self.repo.write("toy/tests/test_cli.py", "")

    def _patch(self, owner, name: str, **how) -> mock.MagicMock:
        patcher = mock.patch.object(owner, name, **how)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def _rows(self, *evidence: str) -> tuple[int, object, str]:
        lines = [f"| R | {cell} | Met |\n" for cell in evidence]
        self.repo.write(DOCUMENT, HEAD + "".join(lines))
        return self.repo.call("toy")


class TheEvidence(_Toy):
    """What is run, what is checked and what is left alone."""

    def test_a_command_with_a_gate_goes_through_it(self):
        code, report, _ = self._rows("`make py-test`")
        self.assertEqual(code, 0)
        self.gate.assert_called_once_with(["toy", "test"])
        self.assertTrue(report["commands"]["make py-test"]["passed"])

    def test_a_command_named_in_two_rows_is_run_once(self):
        self._rows("`make py-test`", "`make py-test` again")
        self.assertEqual(self.gate.call_count, 1)

    def test_a_failing_gate_fails_the_evidence(self):
        code, report, _ = self._rows("`make py-branch`")
        self.assertEqual((code, report["passed"]), (1, False))

    def test_a_gate_that_could_not_run(self):
        self.gate.side_effect = _stopped_gate
        self.assertEqual(self._rows("`make py-test`")[0], 3)

    def test_a_gate_the_flavour_does_not_have(self):
        self.gate.side_effect = None
        self.gate.return_value = 2
        code, report, _ = self._rows("`make py-docs`")
        self.assertEqual(code, 3)
        self.assertIn("problem", report["commands"]["make py-docs"])

    def test_a_command_with_no_gate_is_run_for_its_exit_code(self):
        self.run_.return_value = common.Done(2, "")
        code, report, _ = self._rows("`make py-release`")
        self.assertEqual(code, 1)
        self.assertEqual(
            report["commands"]["make py-release"],
            {"passed": False, "exit_code": 2},
        )

    def test_a_command_that_cannot_run(self):
        self.run_.side_effect = common.CannotRunError("timed out")
        code, report, _ = self._rows("`make py-reference`")
        self.assertEqual(code, 3)
        self.assertEqual(
            report["commands"]["make py-reference"]["problem"], "timed out"
        )

    def test_a_command_not_on_the_list_is_never_run(self):
        code, report, _ = self._rows("`make ship-release`")
        self.assertEqual(code, 0)
        self.assertEqual(report["rows"][0]["not_run"], ["make ship-release"])
        self.run_.assert_not_called()
        self.gate.assert_not_called()

    def test_a_cited_file_that_exists(self):
        report = self._rows("`tests/test_cli.py` and `test_cli`")[1]
        self.assertEqual(report["rows"][0]["missing"], [])

    def test_a_cited_file_inside_the_plugin(self):
        self.repo.write("toy/plugin/bin/check.py", "")
        report = self._rows("`bin/check.py`")[1]
        self.assertEqual(report["rows"][0]["missing"], [])

    def test_a_cited_file_that_does_not_exist(self):
        code, report, _ = self._rows("`tests/test_safety.py`, `test_limits`")
        self.assertEqual(code, 1)
        self.assertEqual(
            report["rows"][0]["missing"],
            ["test_limits.py", "tests/test_safety.py"],
        )

    def test_the_claim_of_a_row_is_reported(self):
        report = self._rows("`test_cli`")[1]
        self.assertEqual(report["rows"][0]["claims"], "Met")


class TheRefusals(_Toy):
    """A document that cannot be used."""

    def test_no_document(self):
        code, report, messages = self.repo.call("toy")
        self.assertEqual((code, report), (2, None))
        self.assertIn("cannot read", messages)

    def test_a_document_with_no_tables(self):
        self.repo.write(DOCUMENT, "# Done\n")
        code, _, messages = self.repo.call("toy")
        self.assertEqual(code, 2)
        self.assertIn("no tables", messages)


class TheScript(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        argv = ["dod_evidence", "--help"]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as raised,
        ):
            runpy.run_path(dod_evidence.__file__, run_name="__main__")
        self.assertEqual(raised.exception.code, 0)
