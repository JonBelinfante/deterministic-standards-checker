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


class _Fenced(_Case):
    def _bash(self, command: str, cwd: str = ".") -> int:
        return self._send(json.dumps({
            "tool_name": "Bash", "tool_input": {"command": command},
            "cwd": str(self.root / cwd),
        }))[0]


class ImplementerFence(_Fenced):
    """What the rule implementer may read and run."""

    policy = "rule-implementer"

    def test_reads_inside_the_repository(self):
        for name in (RULE_CODE, SAMPLE, "CLAUDE.md",
                     f".claude/worktrees/agent-1/{RULE_CODE}"):
            self.assertEqual(self._file("Read", name), 0, name)
        self.assertEqual(self._search("Grep", "python", pattern="a"), 0)
        self.assertEqual(self._call("Grep", pattern="a"), 0)
        self.assertEqual(self._call("Glob", pattern="**/*.py"), 0)

    def test_reads_outside_it(self):
        self.assertEqual(self._call("Read", file_path="/etc/hosts"), 2)
        self.assertEqual(self._call("Read", file_path="../other/a.py"), 2)
        self.assertEqual(self._call("Grep", pattern="a", path="/etc"), 2)
        self.assertEqual(self._call("Glob", pattern="../**/*.py"), 2)

    def test_a_read_that_names_nothing(self):
        self.assertEqual(self._call("Read"), 2)

    def test_a_read_with_no_input(self):
        text = json.dumps({"tool_name": "Read", "tool_input": "x",
                           "cwd": str(self.root)})
        self.assertEqual(self._send(text)[0], 2)

    def test_commands_it_needs(self):
        for command in (
            "python3 -B -m tools.agent_tools.golden_one python PYT-DOC-001",
            "(cd python && make py-import FAMILY=DOC)",
            "grep -rn 'def check' python/pythoncheck 2>/dev/null",
            f"ls {self.root}/python", "git status --short",
            "python3.12 -c 'print(1 + 2)'",
        ):
            self.assertEqual(self._bash(command), 0, command)

    def test_commands_that_go_looking(self):
        for command in (
            "cat /etc/hosts", "cat '/Users/someone/repo/rules.py'",
            "ls ../", "cd .. && ls", "ls ~/.claude", "ls $HOME",
            "ls ${HOME}/x", "curl example.com", "wget example.com",
            "gh repo view", "pip install x", "pip3 download x",
            "python3 -c 'open(\"https://example.com\")'",
            "git clone x y", "git  fetch", "git pull", "git remote add a b",
            "python3 checker.pyz check a.py", "unzip -p a.zip",
            "grep -r doc --include=*.py /", "x=/etc/passwd; cat $x",
        ):
            self.assertEqual(self._bash(command), 2, command)

    def test_a_working_folder_outside_the_repository(self):
        self.assertEqual(self._bash("ls", cwd=".."), 2)

    def test_bash_with_no_command(self):
        self.assertEqual(self._call("Bash"), 2)

    def test_writes_are_judged_as_before(self):
        self.assertEqual(self._file("Write", RULE_CODE), 0)
        self.assertEqual(self._file("Write", SAMPLE), 2)


class VerifierFence(_Fenced):
    """What the verifier may read and run."""

    policy = "verifier"

    def test_reads_and_commands_inside(self):
        self.assertEqual(self._file("Read", RULE_CODE), 0)
        self.assertEqual(self._bash("shasum -a 256 .agent/freeze/doc.json"), 0)

    def test_reads_and_commands_outside(self):
        self.assertEqual(self._call("Read", file_path="/etc/hosts"), 2)
        self.assertEqual(self._bash("gh api user"), 2)

    def test_it_may_not_write(self):
        self.assertEqual(self._file("Write", RULE_CODE), 2)
        self.assertEqual(self._file("Edit", "notes.txt"), 2)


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


class _Phase(_Case):
    """Calls by an agent of the standard phase."""

    def bash(self, command: str) -> int:
        return self._call("Bash", command=command)


TOOL = "python3 -B -m tools.agent_tools."


class Researcher(_Phase):
    """What the researcher may do."""

    policy = "researcher"

    def test_reads_inside_the_repository(self):
        self.assertEqual(self._file("Read", "python/docs/x.md"), 0)
        self.assertEqual(self._call("Read", file_path="/etc/hosts"), 2)
        self.assertEqual(self._call("Grep", pattern="def"), 0)

    def test_writes_in_a_design_folder(self):
        for name in ("rust/docs/design/notes.md",
                     "rust/docs/design/sources/guide.txt"):
            self.assertEqual(self._file("Write", name), 0, name)

    def test_writes_nowhere_else(self):
        for name in ("rust/docs/rust-standard.md", "rust/docs/design",
                     "rust/src/a.py", "docs/design/x.md", "CLAUDE.md",
                     "tools/docs/design/x.md", ".claude/docs/design/x.md"):
            self.assertEqual(self._file("Edit", name), 2, name)
        self.assertEqual(self._call("Write", file_path="/etc/x"), 2)
        self.assertEqual(self._call("Write"), 2)

    def test_runs_source_register(self):
        command = TOOL + "source_register check rust/docs/design/s.json"
        self.assertEqual(self.bash(command), 0)

    def test_runs_nothing_else(self):
        for command in ("ls", TOOL + "gate python test",
                        TOOL + "source_register check a; ls",
                        TOOL + "source_register check a && ls",
                        TOOL + "source_register check $(ls)",
                        TOOL + "source_register check a > b",
                        TOOL + "source_register check a\nls",
                        TOOL + "source_register check /etc/hosts",
                        TOOL + "source_register check ../a"):
            self.assertEqual(self.bash(command), 2, command)

    def test_no_other_tool(self):
        self.assertEqual(self._call("NotebookEdit"), 2)
        self.assertEqual(self._call("Bash"), 2)


class StandardDrafter(_Phase):
    """What the standard drafter may do."""

    policy = "standard-drafter"

    def test_writes_in_a_docs_folder(self):
        for name in ("rust/docs/rust-standard.md",
                     "rust/docs/design/candidates.json"):
            self.assertEqual(self._file("Write", name), 0, name)
        self.assertEqual(self._file("Write", "rust/Makefile"), 2)

    def test_runs_the_lint_and_a_register_check(self):
        lint = TOOL + "rules_lint python --draft --file a.json"
        self.assertEqual(self.bash(lint), 0)
        self.assertEqual(self.bash(TOOL + "source_register check a"), 0)
        self.assertEqual(self.bash(TOOL + "source_register add a"), 2)
        self.assertEqual(self.bash(TOOL + "source_register"), 2)


class ProxyTester(_Phase):
    """What the proxy tester may do."""

    policy = "proxy-tester"

    def test_reads_the_proxy_set_and_the_list(self):
        for name in (".agent/real-files/proxy/a.rs",
                     "rust/docs/design/real-files.json"):
            self.assertEqual(self._file("Read", name), 0, name)

    def test_never_reads_the_held_back_set(self):
        for name in (".agent/real-files/held-back/a.rs",
                     ".agent/real-files/Held-Back/a.rs"):
            self.assertEqual(self._file("Read", name), 2, name)
        self.assertEqual(self._call("Read", file_path="/etc/hosts"), 2)

    def test_searches(self):
        proxy = ".agent/real-files/proxy"
        self.assertEqual(self._search("Grep", proxy, pattern="a"), 0)
        self.assertEqual(self._search("Grep", "rust/docs", pattern="a"), 0)
        for name in (".agent/real-files", ".agent", "rust", "."):
            self.assertEqual(self._search("Grep", name, pattern="a"), 2, name)
        self.assertEqual(self._call("Grep", pattern="a"), 2)
        self.assertEqual(
            self._search("Grep", proxy, pattern="a", glob="../held-back/*"), 2
        )

    def test_writes_in_a_design_folder(self):
        self.assertEqual(self._file("Write", "rust/docs/design/proxy/d.py"), 0)
        self.assertEqual(self._file("Write", "rust/docs/rust-standard.md"), 2)

    def test_runs_proxy_run_only(self):
        run = TOOL + "proxy_run --detectors a.py --files b --seed 1 --sample 5"
        self.assertEqual(self.bash(run), 0)
        self.assertEqual(self.bash("python3 a.py"), 2)


class Architect(_Phase):
    """What the architect may do."""

    policy = "architect"

    def test_writes_the_design_documents(self):
        for name in ("rust/docs/design/rust-checker-delivery-plan.md",
                     "rust/docs/decisions/001-parser.md"):
            self.assertEqual(self._file("Write", name), 0, name)

    def test_does_not_change_the_standard(self):
        for name in ("rust/docs/rust-standard.md",
                     "rust/docs/Rust-Standard.md",
                     "rust/docs/rules-approved.json"):
            self.assertEqual(self._file("Edit", name), 2, name)

    def test_writes_nowhere_else(self):
        for name in ("rust/Makefile", "tools/agent_tools/flavours.json",
                     "docs/new-flavour-guide.md"):
            self.assertEqual(self._file("Write", name), 2, name)

    def test_reads_the_other_flavours(self):
        name = "python/docs/design/python-checker-delivery-plan.md"
        self.assertEqual(self._file("Read", name), 0)
        self.assertEqual(self._call("Read", file_path="/etc/hosts"), 2)

    def test_runs_its_two_tools_only(self):
        self.assertEqual(self.bash(TOOL + "plan_lint rust/docs/plan.md"), 0)
        self.assertEqual(self.bash(TOOL + "touchpoints --like python"), 0)
        for command in ("ls", TOOL + "brief a b --agent c",
                        TOOL + "rules_lint python"):
            self.assertEqual(self.bash(command), 2, command)
