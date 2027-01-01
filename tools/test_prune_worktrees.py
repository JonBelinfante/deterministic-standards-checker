# python-kind: test
"""The tool that removes agent worktrees keeps what it must keep."""

from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import prune_worktrees
from tools.agent_tools import events


def load_tests(
    loader: unittest.TestLoader, tests: unittest.TestSuite, pattern: str
) -> unittest.TestSuite:
    """Turn the event log off, because the tools write to it.

    Args:
        loader: The loader that found this module.
        tests: The tests of this module.
        pattern: The pattern of the file names being loaded.

    Returns:
        The tests of this module.
    """
    os.environ[events.OFF] = "1"
    return tests

ENCODING = "utf-8"
SECONDS = 60


class Repository(unittest.TestCase):
    """A scratch repository with two agent worktrees."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "a@b.c")
        self.git("config", "user.name", "a")
        (self.root / "f.txt").write_text("one\n", encoding=ENCODING)
        self.git("add", "f.txt")
        self.git("commit", "-q", "-m", "one")
        self.clean = self.tree("clean")
        self.busy = self.tree("busy")
        patcher = mock.patch.object(prune_worktrees, "ROOT", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, *arguments: str, cwd: Path | None = None) -> None:
        """Run git in the scratch repository.

        Args:
            *arguments: The arguments.
            cwd: The folder to run in. The repository by default.
        """
        subprocess.run(["git", "-C", str(cwd or self.root), *arguments],
                       check=True, capture_output=True, timeout=SECONDS)

    def tree(self, name: str) -> Path:
        """Add an agent worktree.

        Args:
            name: Its folder name.

        Returns:
            Its path.
        """
        path = self.root / ".claude" / "worktrees" / name
        self.git("worktree", "add", "-q", "-b", f"wt-{name}", str(path))
        return path

    def run_tool(self, *arguments: str) -> tuple[int, str]:
        """Run the tool.

        Args:
            *arguments: Its options.

        Returns:
            The exit code and what it printed.
        """
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = prune_worktrees.main(list(arguments))
        return code, out.getvalue()


class Pruning(Repository):
    """What the tool lists, removes and keeps."""

    def test_it_lists_and_removes_nothing_by_default(self):
        (self.busy / "g.txt").write_text("x\n", encoding=ENCODING)
        code, text = self.run_tool()
        self.assertEqual(code, 0)
        self.assertIn("clean  safe", text)
        self.assertIn("busy  1 uncommitted, 0 unique commits", text)
        self.assertTrue(self.clean.is_dir())

    def test_apply_removes_the_safe_worktree_and_keeps_the_others(self):
        (self.busy / "g.txt").write_text("x\n", encoding=ENCODING)
        self.run_tool("--apply")
        self.assertFalse(self.clean.exists())
        self.assertTrue(self.busy.is_dir())

    def test_a_commit_no_other_branch_holds_is_not_safe(self):
        (self.busy / "g.txt").write_text("x\n", encoding=ENCODING)
        self.git("add", "g.txt", cwd=self.busy)
        self.git("commit", "-q", "-m", "two", cwd=self.busy)
        _, text = self.run_tool("--apply")
        self.assertIn("busy  0 uncommitted, 1 unique commits", text)
        self.assertTrue(self.busy.is_dir())

    def test_force_removes_the_others_and_their_branches(self):
        (self.busy / "g.txt").write_text("x\n", encoding=ENCODING)
        code, text = self.run_tool("--apply", "--force")
        self.assertEqual(code, 0)
        self.assertIn("2 listed, 2 removed, 0 failed", text)
        self.assertFalse(self.busy.exists())
        branches = subprocess.run(
            ["git", "-C", str(self.root), "branch"], capture_output=True,
            text=True, check=True, timeout=SECONDS).stdout
        self.assertNotIn("wt-", branches)

    def test_a_failure_to_remove_gives_exit_one(self):
        with mock.patch.object(prune_worktrees, "remove",
                               return_value=False):
            code, text = self.run_tool("--apply")
        self.assertEqual(code, 1)
        self.assertIn("2 failed", text)
