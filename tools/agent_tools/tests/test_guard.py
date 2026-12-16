# python-kind: test
"""Tests of the hook .claude/hooks/guard.py."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPOSITORY = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY / ".claude" / "hooks" / "guard.py"
GUARD = runpy.run_path(str(SCRIPT))
AUTHOR = "clause-author"
PROTECTED = "golden-protected"
SAMPLE = "python/testdata/golden/PYT-DOC-001/fail/a.py"
CLAUSES = "python/tools/clauses/doc_001.py"
RULE_CODE = "python/pythoncheck/rules/docstrings.py"


class _Case(unittest.TestCase):
    policy = AUTHOR

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        flavours = self.root / "tools" / "agent_tools" / "flavours.json"
        flavours.parent.mkdir(parents=True)
        flavours.write_text(
            json.dumps({"python": {"folder": "python"},
                        "bash": {"folder": "bash"}}),
            encoding="utf-8",
        )

    def _send(self, text: str) -> tuple[object, str]:
        err = io.StringIO()
        with (
            mock.patch("sys.stdin", io.StringIO(text)),
            contextlib.redirect_stderr(err),
        ):
            try:
                code = GUARD["main"]([self.policy], root=self.root)
            except SystemExit as stopped:
                code = stopped.code
        return code, err.getvalue()

    def _call(self, tool: str, **given: object) -> int:
        call = {"tool_name": tool, "tool_input": given,
                "cwd": str(self.root)}
        return self._send(json.dumps(call))[0]

    def _file(self, tool: str, name: str) -> int:
        return self._call(tool, file_path=str(self.root / name))

    def _search(self, tool: str, name: str, **given: object) -> int:
        return self._call(tool, path=str(self.root / name), **given)


class ClauseAuthorReads(_Case):
    """What the clause author may read."""

    def test_allowed(self):
        for name in (SAMPLE, CLAUSES, "python/docs/python-standard.md",
                     "python/docs/rules-approved.json",
                     "bash/docs/bash-standard.md"):
            self.assertEqual(self._file("Read", name), 0, name)

    def test_refused(self):
        for name in (RULE_CODE, "python/pythoncheck/data/rules.json",
                     "python/tests/test_rules_docstrings.py",
                     "python/corpus/expected.json", "CLAUDE.md",
                     "python/docs/design/plan.md",
                     "python/docs/old/python-standard.md",
                     "python/testdata/comfort/a.py",
                     "elsewhere/docs/python-standard.md"):
            self.assertEqual(self._file("Read", name), 2, name)

    def test_two_dots_are_resolved_first(self):
        name = "python/testdata/golden/../../pythoncheck/cli.py"
        self.assertEqual(self._file("Read", name), 2)

    def test_a_link_out_of_an_allowed_folder(self):
        folder = self.root / "python" / "testdata" / "golden"
        folder.mkdir(parents=True)
        (folder / "link").symlink_to(self.root / "python" / "pythoncheck")
        name = "python/testdata/golden/link/cli.py"
        self.assertEqual(self._file("Read", name), 2)

    def test_a_copy_in_a_worktree(self):
        name = f".claude/worktrees/agent-1/{SAMPLE}"
        self.assertEqual(self._file("Read", name), 2)

    def test_a_relative_path_is_taken_from_the_working_folder(self):
        self.assertEqual(self._call("Read", file_path=SAMPLE), 0)
        self.assertEqual(self._call("Read", file_path=RULE_CODE), 2)


class ClauseAuthorSearches(_Case):
    """What the clause author may search."""

    golden = "python/testdata/golden"

    def test_a_search_inside_an_allowed_folder(self):
        self.assertEqual(self._search("Grep", self.golden, pattern="a"), 0)
        self.assertEqual(
            self._search("Glob", self.golden, pattern="**/*.py"), 0
        )

    def test_a_search_with_no_path(self):
        self.assertEqual(self._call("Grep", pattern="def"), 2)
        self.assertEqual(self._call("Glob", pattern="**/*.py"), 2)

    def test_a_folder_that_holds_more_than_is_allowed(self):
        for name in ("python", "python/docs", "python/testdata", "."):
            self.assertEqual(self._search("Grep", name, pattern="a"), 2, name)

    def test_a_glob_that_climbs_out(self):
        for pattern in ("../../**/*.py", "/etc/*", "~/*", "{a,/etc}/*"):
            self.assertEqual(
                self._search("Glob", self.golden, pattern=pattern), 2, pattern
            )

    def test_a_grep_file_filter_that_climbs_out(self):
        self.assertEqual(
            self._search("Grep", self.golden, pattern="a", glob="../**"), 2
        )

    def test_a_grep_may_search_for_any_text(self):
        self.assertEqual(
            self._search("Grep", self.golden, pattern="../x{2}"), 0
        )


class ClauseAuthorWrites(_Case):
    """What the clause author may write."""

    def test_allowed(self):
        for tool in ("Write", "Edit"):
            self.assertEqual(self._file(tool, SAMPLE), 0)
            self.assertEqual(self._file(tool, CLAUSES), 0)

    def test_refused(self):
        for name in (RULE_CODE, "python/docs/rules-approved.json",
                     "python/docs/python-standard.md",
                     "python/TestData/golden/x.py"):
            self.assertEqual(self._file("Write", name), 2, name)

    def test_a_tool_it_should_not_have(self):
        self.assertEqual(self._file("NotebookEdit", SAMPLE), 2)


class GoldenProtected(_Case):
    """What the rule implementer and the hardener may change."""

    policy = PROTECTED

    def test_allowed(self):
        for name in (RULE_CODE, "python/pythoncheck/data/rules.json",
                     "python/tests/test_rules_docstrings.py",
                     f".claude/worktrees/agent-1/{RULE_CODE}"):
            self.assertEqual(self._file("Write", name), 0, name)

    def test_refused(self):
        for name in (SAMPLE, CLAUSES, "python/docs/rules-approved.json",
                     "tools/agent_tools/mutate.py", ".agent/freeze/doc.json",
                     ".claude/hooks/guard.py", ".claude/settings.json",
                     ".claude", ".claude/worktrees/agent-1/.claude/x.json",
                     f".claude/worktrees/agent-1/{SAMPLE}"):
            self.assertEqual(self._file("Edit", name), 2, name)

    def test_case_does_not_get_round_it(self):
        for name in ("python/TestData/Golden/a.py", "python/Tools/CLAUSES/a",
                     ".Claude/settings.json"):
            self.assertEqual(self._file("Write", name), 2, name)

    def test_another_checkouts_samples(self):
        code = self._call("Write", file_path=f"/somewhere/else/{SAMPLE}")
        self.assertEqual(code, 2)

    def test_a_link_to_the_samples(self):
        folder = self.root / "python" / "testdata" / "golden"
        folder.mkdir(parents=True)
        (self.root / "shortcut").symlink_to(folder)
        self.assertEqual(self._file("Write", "shortcut/a.py"), 2)

    def test_the_main_checkout_from_a_worktree(self):
        worktree = self.root / ".claude" / "worktrees" / "agent-1"

        def write(path):
            return self._send(json.dumps({
                "tool_name": "Write", "cwd": str(worktree),
                "tool_input": {"file_path": str(path)},
            }))[0]

        self.assertEqual(write(worktree / RULE_CODE), 0)
        self.assertEqual(write(self.root / RULE_CODE), 2)

    def test_a_tool_the_policy_does_not_cover(self):
        self.assertEqual(self._file("Read", RULE_CODE), 2)


class ItFailsClosed(_Case):
    """Anything that cannot be judged is refused."""

    def test_input_that_is_not_json(self):
        code, err = self._send("not json")
        self.assertEqual(code, 2)
        self.assertIn("could not be checked", err)

    def test_input_with_fields_missing(self):
        for text in ("{}", "[]", '{"tool_name": "Read"}',
                     '{"tool_name": "Read", "tool_input": "x"}',
                     '{"tool_name": "Read", "tool_input": {"file_path": 3}}'):
            self.assertEqual(self._send(text)[0], 2, text)

    def test_the_list_of_flavours_is_missing(self):
        (self.root / "tools" / "agent_tools" / "flavours.json").unlink()
        self.assertEqual(self._file("Read", SAMPLE), 2)


class AsClaudeCodeRunsIt(unittest.TestCase):
    """The real command, from another folder."""

    def _run(self, arguments, call):
        with tempfile.TemporaryDirectory() as folder:
            done = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), *arguments],
                input=call, cwd=folder, capture_output=True, text=True,
                check=False, timeout=60,
            )
        return done.returncode, done.stderr

    def _read(self, name):
        return json.dumps({
            "tool_name": "Read", "cwd": str(REPOSITORY),
            "tool_input": {"file_path": str(REPOSITORY / name)},
        })

    def test_an_allowed_call_exits_0(self):
        self.assertEqual(self._run([AUTHOR], self._read(SAMPLE)), (0, ""))

    def test_a_refused_call_exits_2_with_a_reason(self):
        code, err = self._run([AUTHOR], self._read(RULE_CODE))
        self.assertEqual(code, 2)
        self.assertIn("you may read only", err)

    def test_a_crash_exits_2(self):
        code, err = self._run([AUTHOR], "")
        self.assertEqual(code, 2)
        self.assertIn("could not be checked", err)

    def test_an_unknown_policy_exits_2(self):
        self.assertEqual(self._run(["anything"], "{}")[0], 2)

    def test_it_runs_as_a_script_in_this_process(self):
        with (
            mock.patch("sys.argv", ["guard", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(str(SCRIPT), run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
