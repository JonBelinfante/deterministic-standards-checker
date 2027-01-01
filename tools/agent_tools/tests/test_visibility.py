# python-kind: test
"""Tests that every tool says what a person can see of it."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

FOLDER = Path(__file__).resolve().parents[1]
README = (FOLDER / "README.md").read_text(encoding="utf-8")
SECTION = README.split("## What you can watch")[1].split("## Considered")[0]
NAMED = set(re.findall(r"`([a-z_]+)`", SECTION))
NOT_TOOLS = {"__init__"}


class TheVisibilityTable(unittest.TestCase):
    """No tool is left out of the table in the README."""

    def test_every_module_is_named_in_the_table(self):
        modules = {path.stem for path in FOLDER.glob("*.py")} - NOT_TOOLS
        self.assertEqual(sorted(modules - NAMED - {"flavours"}), [])

    def test_the_tools_that_log_still_do(self):
        for name in ("gate", "mutate", "dod_evidence", "takeback",
                     "proxy_run", "progress"):
            text = (FOLDER / f"{name}.py").read_text(encoding="utf-8")
            self.assertIn("events.", text, name)
