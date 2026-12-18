# python-kind: test
"""Tests for the reuse map of the agent definitions."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import reuse_map

ROOT = Path(__file__).resolve().parents[3]
ENCODING = "utf-8"


def _run(*arguments: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = reuse_map.main(list(arguments))
    return code, out.getvalue(), err.getvalue()


class TheRepositoryMap(unittest.TestCase):
    def test_the_committed_map_is_current(self):
        self.assertEqual(_run()[0], 0, "run reuse_map --apply")

    def test_the_map_names_what_is_shared(self):
        text = (ROOT / reuse_map.TARGET).read_text(encoding=ENCODING)
        for part in ("Section: Tool map", "Blind author", "--write"):
            self.assertIn(part, text)

    def test_a_section_of_one_role_is_not_listed(self):
        text = reuse_map.render(ROOT)
        self.assertNotIn("The verdict", text)


class AScratchCopy(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(ROOT / ".claude/agents", self.root / ".claude/agents")
        (self.root / "docs/agents").mkdir(parents=True)

    def test_a_missing_map_cannot_be_read(self):
        code, _out, err = _run("--root", str(self.root))
        self.assertEqual(code, 2)
        self.assertIn("reuse_map:", err)

    def test_apply_writes_it_and_then_it_is_current(self):
        self.assertEqual(_run("--apply", "--root", str(self.root))[0], 0)
        self.assertEqual(_run("--root", str(self.root))[0], 0)

    def test_a_changed_definition_makes_it_out_of_date(self):
        _run("--apply", "--root", str(self.root))
        path = self.root / ".claude/agents/verifier.md"
        text = path.read_text(encoding=ENCODING)
        path.write_text(text + "\n## Where you work\n", encoding=ENCODING)
        code, out, _err = _run("--root", str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("out of date", out)


class TheEntryPoint(unittest.TestCase):
    def test_the_module_runs_as_a_script(self):
        with (
            mock.patch.object(sys, "argv", ["reuse_map"]),
            self.assertRaises(SystemExit) as raised,
        ):
            runpy.run_path(reuse_map.__file__, run_name="__main__")
        self.assertEqual(raised.exception.code, 0)
