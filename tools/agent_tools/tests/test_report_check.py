# python-kind: test
"""Tests of report_check: each keyword, and each role's schema."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, report_check

ENCODING = "utf-8"
COMMON = {
    "task": "T1", "files_changed": [], "gates": [], "readings": [],
    "raised": [],
}
VALID = {
    "clause-author": {
        **COMMON, "rules": [{"rule": "CMP-NAMING-001", "clauses": 3}],
    },
    "rule-implementer": {
        **COMMON, "rules": [{"rule": "CMP-NAMING-001", "passed": True}],
    },
    "verifier": {
        **COMMON, "verdict": "fail", "freeze": {"changed": []},
        "mutations": [{
            "rule": "X", "line": 9, "before": "a < b", "after": "a <= b",
            "verdict": "missing-sample", "reason": "No sample where a is b.",
        }],
        "problems": [{"file": "a.py", "line": 3, "rule": "X", "what": "y"}],
    },
    "researcher": {
        **COMMON, "sources": 4, "decisions_for_jon": [], "risks": [],
    },
    "standard-drafter": {
        **COMMON, "decisions_for_jon": [], "proxy_candidates": [],
        "rules": [{"family": "DOC", "kept": 3, "narrowed": 1, "dropped": 0}],
    },
    "architect": {
        **COMMON, "decisions_for_jon": [], "touchpoints": ["tools/t.py"],
        "tasks": [{"phase": "Phase 0", "count": 7}],
    },
    "proxy-tester": {
        **COMMON, "not_proved": [],
        "rules": [{"rule": "X", "hits": 4, "recommendation": "narrow"}],
    },
    "scaffolder": {
        **COMMON, "leftovers": [],
        "touchpoints": {"done": ["tools/t.py"], "manual": []},
    },
    "parser-builder": {
        **COMMON, "oracle_differences": [],
        "constructs": {"covered": ["strings"], "deferred": []},
    },
    "facts-builder": {
        **COMMON, "facts": [{"fact": "scopes", "rules": ["TOY-NAME-001"]}],
    },
    "corpus-author": {
        **COMMON, "rules_without_failing_file": [],
        "sets": [{"set": "good", "count": 20}],
    },
    "hardener": {
        **COMMON, "own_standard_findings": 0,
        "coverage": {"lines": 100, "arcs": 100},
        "mutations": {"breaks": 40, "survivors": []},
    },
    "release-engineer": {
        **COMMON, "plugin_compare": "identical", "dry_run": "stopped",
        "build": {"checksum": "abc", "reproducible": True},
    },
    "dod-auditor": {
        **COMMON, "open_items": [], "stale_documents": [],
        "rows": {"met": 20, "not_applicable": 4, "open": 1},
    },
}


def _run_tool(role: str, text: str | None) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "report.json"
        if text is not None:
            path.write_text(text, encoding=ENCODING)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = report_check.main([role, str(path)])
    return code, out.getvalue(), err.getvalue()


def _problems_of(role: str, report: object) -> list[str]:
    return json.loads(_run_tool(role, json.dumps(report))[1])["problems"]


class EachRole(unittest.TestCase):
    def test_a_valid_report_passes(self):
        for role, report in VALID.items():
            with self.subTest(role=role):
                self.assertEqual(_problems_of(role, report), [])

    def test_each_required_field_is_required(self):
        for role, report in VALID.items():
            for name in report:
                short = {
                    key: value for key, value in report.items() if key != name
                }
                with self.subTest(role=role, field=name):
                    self.assertEqual(
                        _problems_of(role, short), [f"$.{name}: missing"]
                    )

    def test_every_schema_has_the_five_common_fields(self):
        for path in report_check.SCHEMAS.glob("*.json"):
            schema = json.loads(path.read_text(encoding=ENCODING))
            with self.subTest(schema=path.name):
                self.assertLessEqual(set(COMMON), set(schema["required"]))


class TheKeywords(unittest.TestCase):
    def test_type(self):
        report = {**VALID["clause-author"], "task": 7}
        self.assertEqual(
            _problems_of("clause-author", report), ["$.task: expected string"]
        )

    def test_a_boolean_is_not_an_integer(self):
        report = {**COMMON, "rules": [{"rule": "X", "clauses": True}]}
        self.assertEqual(
            _problems_of("clause-author", report),
            ["$.rules[0].clauses: expected integer"],
        )

    def test_an_integer_is_not_a_boolean(self):
        report = {**COMMON, "rules": [{"rule": "X", "passed": 1}]}
        self.assertEqual(
            _problems_of("rule-implementer", report),
            ["$.rules[0].passed: expected boolean"],
        )

    def test_enum(self):
        report = {**VALID["verifier"], "verdict": "maybe"}
        self.assertEqual(
            _problems_of("verifier", report),
            ["$.verdict: expected one of pass, fail"],
        )

    def test_a_mutation_finding_must_be_classified(self):
        report = dict(VALID["verifier"])
        finding = dict(report["mutations"][0])
        del finding["verdict"]
        report["mutations"] = [finding]
        self.assertEqual(
            _problems_of("verifier", report),
            ["$.mutations[0].verdict: missing"],
        )

    def test_items_give_the_index(self):
        report = {**COMMON, "files_changed": ["a", 2], "rules": []}
        self.assertEqual(
            _problems_of("clause-author", report),
            ["$.files_changed[1]: expected string"],
        )

    def test_properties_are_followed_inwards(self):
        report = {**VALID["verifier"], "freeze": {}}
        self.assertEqual(
            _problems_of("verifier", report), ["$.freeze.changed: missing"]
        )


class TheAnswer(unittest.TestCase):
    def test_a_good_report_is_exit_zero(self):
        text = json.dumps(VALID["verifier"])
        self.assertEqual(_run_tool("verifier", text)[0], 0)

    def test_a_bad_report_is_exit_one(self):
        self.assertEqual(_run_tool("verifier", "{}")[0], 1)

    def test_a_report_that_is_not_json_is_exit_one(self):
        code, out, _err = _run_tool("verifier", "all done!")
        self.assertEqual(code, 1)
        self.assertIn("not JSON", out)

    def test_a_report_inside_a_code_fence_is_refused(self):
        text = f"```json\n{json.dumps(VALID['verifier'])}\n```\n"
        code, out, _err = _run_tool("verifier", text)
        self.assertEqual(code, 1)
        self.assertIn("not JSON", out)

    def test_a_reading_needs_its_options_and_a_recommendation(self):
        reading = {"rule": "CMP-NAMING-001", "text": "Names are lower case."}
        report = {**VALID["verifier"], "readings": [reading]}
        self.assertEqual(
            _problems_of("verifier", report),
            ["$.readings[0].options: missing",
             "$.readings[0].recommendation: missing"],
        )

    def test_a_missing_report_is_exit_two(self):
        code, _out, err = _run_tool("verifier", None)
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err)


class Decisions(unittest.TestCase):
    """What only Jon can answer is kept apart from what was raised."""

    DECISION = (("question", "Keep it?"), ("recommendation", "Yes."))

    def test_every_role_accepts_the_old_form_and_the_new(self):
        for role, report in VALID.items():
            with self.subTest(role=role):
                self.assertEqual(_problems_of(role, report), [])
                new = {**report, "decisions_needed": [dict(self.DECISION)]}
                self.assertEqual(_problems_of(role, new), [])

    def test_a_decision_needs_its_question_and_recommendation(self):
        report = {**VALID["verifier"], "decisions_needed": [{"question": "?"}]}
        self.assertEqual(
            _problems_of("verifier", report),
            ["$.decisions_needed[0].recommendation: missing"],
        )

    def test_every_schema_has_the_field_and_does_not_require_it(self):
        for path in sorted(report_check.SCHEMAS.glob("*.json")):
            schema = json.loads(path.read_text(encoding=ENCODING))
            with self.subTest(role=path.stem):
                self.assertIn("decisions_needed", schema["properties"])
                self.assertNotIn("decisions_needed", schema["required"])


class TheCheckFunction(unittest.TestCase):
    """report_check.check, for takeback."""

    def test_the_problems_of_a_text(self):
        self.assertEqual(report_check.check("verifier", "{}")[0][:2], "$.")
        self.assertEqual(
            report_check.check("verifier", json.dumps(VALID["verifier"])), []
        )

    def test_an_unknown_role(self):
        with self.assertRaises(common.UsageError):
            report_check.check("cook", "{}")


class Writing(unittest.TestCase):
    """--write keeps the report where takeback reads it."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        (self.root / ".git").write_text("gitdir: x", encoding=ENCODING)
        (self.root / "sub").mkdir()

    def _write(self, text, *more, cwd=None):
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch("sys.stdin", io.StringIO(text)),
            mock.patch("pathlib.Path.cwd", return_value=cwd or self.root),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = report_check.main(
                ["rule-implementer", *more] if more else ["rule-implementer"]
            )
        return code, out.getvalue(), err.getvalue()

    def test_the_report_is_saved_and_checked(self):
        text = json.dumps(VALID["rule-implementer"])
        code, out, _ = self._write(text, "--write", "R-1")
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(out)["passed"])
        saved = self.root / ".agent" / "reports" / "R-1.json"
        self.assertEqual(saved.read_text(encoding=ENCODING), text)

    def test_from_a_folder_below_the_root(self):
        text = json.dumps(VALID["rule-implementer"])
        self._write(text, "--write", "R-1", cwd=self.root / "sub")
        self.assertTrue((self.root / ".agent/reports/R-1.json").is_file())
        self.assertFalse((self.root / "sub" / ".agent").exists())

    def test_a_report_with_problems_is_saved_and_refused(self):
        code, out, _ = self._write("{}", "--write", "R-1")
        self.assertEqual(code, 1)
        self.assertIn("$.task: missing", out)
        self.assertTrue((self.root / ".agent/reports/R-1.json").is_file())

    def test_the_refusals(self):
        for more in (
            (), ("--write", "../x"), ("also.json", "--write", "R-1"),
        ):
            with self.subTest(more=more):
                code, _, err = self._write("{}", *more)
                self.assertEqual(code, 2)
                self.assertIn("report_check:", err)


class TheSchemaItself(unittest.TestCase):
    def _refusal(self, schema: object) -> str:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "role.json"
            path.write_text(json.dumps(schema), encoding=ENCODING)
            with mock.patch.object(report_check, "SCHEMAS", Path(folder)):
                code, _out, err = _run_tool("role", "{}")
        self.assertEqual(code, 2)
        return err

    def test_a_keyword_outside_the_subset_is_refused(self):
        self.assertIn("minLength", self._refusal({"minLength": 1}))

    def test_a_nested_keyword_outside_the_subset_is_refused(self):
        schema = {"items": {"properties": {"a": {"pattern": "x"}}}}
        self.assertIn("pattern", self._refusal(schema))

    def test_a_type_outside_the_subset_is_refused(self):
        self.assertIn("number", self._refusal({"type": "number"}))


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["report_check", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(report_check.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
