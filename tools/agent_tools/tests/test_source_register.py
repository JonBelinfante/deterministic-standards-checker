# python-kind: test
"""Tests of source_register."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import source_register

REGISTER = "flavour/docs/design/sources.json"
SAVED = "flavour/docs/design/sources/guide.txt"


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        saved = self.root / SAVED
        saved.parent.mkdir(parents=True)
        saved.write_text("Use tabs.\n", encoding="utf-8")

    def run_tool(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = source_register.main(list(argv), root=self.root)
        return code, out.getvalue(), err.getvalue()

    def add(
        self, name: str = "guide", date: str = "2026-12-16", file: str = SAVED
    ) -> int:
        return self.run_tool(
            "add", REGISTER, "--id", name, "--url", "https://example.org/g",
            "--retrieved", date, "--file", file,
        )[0]


class Adding(_Case):
    """What `add` records and refuses."""

    def test_a_first_source(self):
        self.assertEqual(self.add(), 0)
        entries = json.loads((self.root / REGISTER).read_text("utf-8"))
        entry = entries["sources"][0]
        self.assertEqual(entry["file"], SAVED)
        self.assertEqual(entry["size"], 10)
        self.assertEqual(len(entry["sha256"]), 64)

    def test_entries_are_sorted_by_id(self):
        self.add("zebra")
        self.add("apple")
        entries = json.loads((self.root / REGISTER).read_text("utf-8"))
        self.assertEqual(
            [entry["id"] for entry in entries["sources"]], ["apple", "zebra"]
        )

    def test_an_id_used_twice(self):
        self.add()
        self.assertEqual(self.add(), 2)

    def test_a_date_in_another_form(self):
        self.assertEqual(self.add(date="16/12/2026"), 2)
        self.assertEqual(self.add(date="2026-13-45"), 2)

    def test_a_file_outside_the_repository(self):
        self.assertEqual(self.add(file="../elsewhere.txt"), 2)

    def test_a_file_that_is_not_there(self):
        self.assertEqual(self.add(file="flavour/none.txt"), 3)


class Checking(_Case):
    """What `check` notices."""

    def test_unchanged(self):
        self.add()
        self.assertEqual(self.run_tool("check", REGISTER)[0], 0)

    def test_changed(self):
        self.add()
        (self.root / SAVED).write_text("Use spaces.\n", encoding="utf-8")
        code, out, _ = self.run_tool("check", REGISTER)
        self.assertEqual(code, 1)
        self.assertIn("guide: the saved text has changed", out)

    def test_missing(self):
        self.add()
        (self.root / SAVED).unlink()
        code, out, _ = self.run_tool("check", REGISTER)
        self.assertEqual(code, 1)
        self.assertIn("guide: the saved text is missing", out)

    def test_an_empty_register(self):
        (self.root / REGISTER).write_text('{"sources": []}', encoding="utf-8")
        self.assertEqual(self.run_tool("check", REGISTER)[0], 0)

    def test_no_register(self):
        self.assertEqual(self.run_tool("check", REGISTER)[0], 3)

    def test_a_register_in_another_form(self):
        (self.root / REGISTER).write_text("[]", encoding="utf-8")
        self.assertEqual(self.run_tool("check", REGISTER)[0], 3)


class TheCommandLine(unittest.TestCase):
    """The script runs as a module."""

    def test_help(self):
        argv = ["source_register", "--help"]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as stopped,
        ):
            runpy.run_path(source_register.__file__, run_name="__main__")
        self.assertEqual(stopped.exception.code, 0)
