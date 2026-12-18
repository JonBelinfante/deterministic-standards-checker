# python-kind: test
"""Tests of the guard's rule that a worktree agent reads its brief."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile

from tools.agent_tools.tests import test_guard


class BriefByPath(test_guard._Fenced):
    """A worktree agent reads its brief in the main checkout."""

    policy = "rule-implementer"

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.main = Path(folder.name).resolve()
        briefs = self.main / ".agent" / "briefs"
        briefs.mkdir(parents=True)
        (briefs / "B-1.md").write_text("brief", encoding="utf-8")
        (briefs / "B-1.json").write_text("{}", encoding="utf-8")
        (briefs / "link.md").symlink_to("/etc/hosts")
        (briefs / "sub").mkdir()
        (briefs / "sub" / "B-2.md").write_text("x", encoding="utf-8")
        (self.main / "CLAUDE.md").write_text("x", encoding="utf-8")
        (self.main / ".agent" / "freeze").mkdir()
        freeze = self.main / ".agent" / "freeze" / "m.md"
        freeze.write_text("x", encoding="utf-8")
        common = self.main / ".git"
        (common / "worktrees" / "wt").mkdir(parents=True)
        own = common / "worktrees" / "wt"
        (own / "commondir").write_text("../..\n", encoding="utf-8")
        (self.root / ".git").write_text(
            f"gitdir: {common}/worktrees/wt\n", encoding="utf-8"
        )

    def _main(self, tool: str, name: str) -> int:
        return self._call(tool, file_path=str(self.main / name))

    def test_the_brief_is_read(self):
        for policy in ("rule-implementer", "verifier", "architect"):
            self.policy = policy
            with self.subTest(policy=policy):
                self.assertEqual(self._main("Read", ".agent/briefs/B-1.md"), 0)

    def test_nothing_else_in_the_main_checkout(self):
        for name in (
            ".agent/briefs/B-1.json", ".agent/briefs/sub/B-2.md",
            ".agent/briefs/link.md", "CLAUDE.md", ".agent/freeze/m.md",
            ".agent/briefs/../freeze/m.md", ".agent/briefs/missing.json",
            ".agent/briefs", ".agent/real-files/held-back/a.md",
        ):
            with self.subTest(name=name):
                self.assertEqual(self._main("Read", name), 2)

    def test_only_a_read_of_it(self):
        name = ".agent/briefs/B-1.md"
        self.assertEqual(self._call("Grep", pattern="a", path=str(
            self.main / ".agent" / "briefs")), 2)
        self.assertEqual(self._call("Glob", pattern="*.md", path=str(
            self.main / ".agent" / "briefs")), 2)
        self.assertEqual(self._main("Write", name), 2)
        self.assertEqual(self._main("Edit", name), 2)
        command = f"cat {self.main / name}"
        self.assertEqual(self._call("Bash", command=command), 2)

    def test_other_paths_stay_refused(self):
        self.assertEqual(self._call("Read", file_path="/etc/hosts"), 2)
        other = self.main / ".claude" / "worktrees" / "other" / "a.md"
        self.assertEqual(self._call("Read", file_path=str(other)), 2)

    def test_the_worktree_itself_is_still_readable(self):
        self.assertEqual(self._file("Read", "CLAUDE.md"), 0)

    def test_not_a_worktree(self):
        (self.root / ".git").unlink()
        self.assertEqual(self._main("Read", ".agent/briefs/B-1.md"), 2)

    def test_a_git_file_that_cannot_be_used(self):
        for text in ("not a gitdir line", f"gitdir: {self.main}/nowhere"):
            (self.root / ".git").write_text(text, encoding="utf-8")
            with self.subTest(text=text):
                self.assertEqual(self._main("Read", ".agent/briefs/B-1.md"), 2)

    def test_the_reader_runs_as_a_script(self):
        script = test_guard.SCRIPT.with_name("briefs.py")
        for name, code in ((".agent/briefs/B-1.md", 0), ("CLAUDE.md", 1)):
            done = subprocess.run(
                [sys.executable, "-B", str(script), str(self.root),
                 str(self.main / name)],
                check=False, capture_output=True, timeout=30,
            )
            self.assertEqual(done.returncode, code, name)


class WorktreeFence(test_guard._Fenced):
    """The hook runs in the main checkout, the agent in a worktree."""

    policy = "verifier"

    def setUp(self):
        super().setUp()
        base = self.root / ".claude" / "worktrees"
        self.tree = base / "agent-1"
        self.other = base / "agent-2"
        for folder in (self.tree, self.other, self.root / ".agent" / "briefs",
                       self.root / "markdown" / ".agent" / "held-back"):
            folder.mkdir(parents=True)
        for path in (self.tree / "a.md", self.other / "a.md",
                     self.root / "CLAUDE.md",
                     self.root / ".agent" / "briefs" / "B-1.md",
                     self.root / "markdown" / ".agent" / "held-back" / "f.md"):
            path.write_text("x", encoding="utf-8")
        own = self.root / ".git" / "worktrees" / "agent-1"
        own.mkdir(parents=True)
        (own / "commondir").write_text("../..\n", encoding="utf-8")
        (self.tree / ".git").write_text(f"gitdir: {own}\n", encoding="utf-8")

    def _read(self, path: Path, cwd: Path) -> int:
        call = {"tool_name": "Read", "tool_input": {"file_path": str(path)},
                "cwd": str(cwd)}
        return self._send(json.dumps(call))[0]

    def test_the_agents_own_tree_and_its_brief(self):
        self.assertEqual(self._read(self.tree / "a.md", self.tree), 0)
        brief = self.root / ".agent" / "briefs" / "B-1.md"
        self.assertEqual(self._read(brief, self.tree), 0)

    def test_nothing_else_in_the_main_checkout(self):
        for path in (self.root / "CLAUDE.md", self.other / "a.md",
                     self.root / "markdown" / ".agent" / "held-back" / "f.md",
                     Path("/etc/hosts")):
            with self.subTest(path=path):
                self.assertEqual(self._read(path, self.tree), 2)

    def test_a_call_from_the_main_checkout_is_not_changed(self):
        self.assertEqual(self._read(self.root / "CLAUDE.md", self.root), 0)
        self.assertEqual(self._read(self.other / "a.md", self.root), 0)

    def test_a_command_in_the_tree_cannot_name_the_main_checkout(self):
        command = f"cat {self.root / 'CLAUDE.md'}"
        call = {"tool_name": "Bash", "tool_input": {"command": command},
                "cwd": str(self.tree)}
        self.assertEqual(self._send(json.dumps(call))[0], 2)
