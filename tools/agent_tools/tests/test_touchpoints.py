# python-kind: test
"""Tests of touchpoints."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import re
import runpy
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common, touchpoints

REPOSITORY = Path(__file__).resolve().parents[3]
GUIDE = REPOSITORY / "docs" / "new-flavour-guide.md"
SECTION = "#### Touchpoints outside the flavour folder"


def _run(*argv: str, root: Path = REPOSITORY) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = touchpoints.main(list(argv), root=root)
    return code, out.getvalue(), err.getvalue()


def _guide_files() -> set[str]:
    section = GUIDE.read_text(encoding="utf-8").split(SECTION)[1]
    found = set()
    for row in section.split("\n### ")[0].splitlines():
        if row.startswith("| "):
            found.update(re.findall(r"`([^`]+)`", row.split("|")[1]))
    return {name for name in found if (REPOSITORY / name).is_file()}


class FakeTree(unittest.TestCase):
    """What is and is not listed, on a few files."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        files = {
            "workflow.yml": "paths:\n  - python/**\n  - docker/**\n",
            "notes.md": "Python is released.\nuse python3 here\n",
            "compose.md": "see docker-compose/README.md\n",
            "python/inside.md": "pythoncheck\n",
            "tools/agent_tools/own.md": "pythoncheck\n",
        }
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        (self.root / "image.bin").write_bytes(b"\xff\xfe")
        listed = [*files, "image.bin", "deleted.md", ""]
        patcher = mock.patch.object(
            common, "run",
            return_value=common.Done(0, "\0".join(listed)),
        )
        self.git = patcher.start()
        self.addCleanup(patcher.stop)

    def _files(self, *argv: str) -> list[dict[str, object]]:
        code, out, _ = _run(*argv, root=self.root)
        self.assertEqual(code, 0)
        return json.loads(out)["files"]

    def test_the_lines_that_name_a_flavour(self):
        self.assertEqual(self._files("--like", "python"), [
            {"file": "notes.md", "lines": [1]},
            {"file": "workflow.yml", "lines": [2]},
        ])

    def test_a_folder_is_not_found_inside_a_longer_one(self):
        found = self._files("--like", "dockerfile")
        self.assertEqual(found, [{"file": "workflow.yml", "lines": [3]}])

    def test_whether_the_new_flavour_is_named(self):
        found = self._files("--like", "python", "--new", "dockerfile")
        self.assertEqual(
            [one["names_new"] for one in found], [False, True]
        )

    def test_a_short_tag_prefix_is_not_searched_for(self):
        self.assertEqual(self._files("--like", "bash"), [])

    def test_git_failing(self):
        self.git.return_value = common.Done(128, "")
        code, _, err = _run("--like", "python", root=self.root)
        self.assertEqual(code, 3)
        self.assertIn("git could not", err)


class ThisRepository(unittest.TestCase):
    """The tool finds what was once listed by hand."""

    def test_every_file_in_the_guide(self):
        # The two runs the architect is told to make: the shared tools
        # do not all name Python.
        found = set()
        for flavour in ("python", "dockerfile"):
            code, out, _ = _run("--like", flavour)
            self.assertEqual(code, 0)
            found.update(one["file"] for one in json.loads(out)["files"])
        expected = _guide_files()
        self.assertGreater(len(expected), 15)
        self.assertEqual(expected - found, set())

    def test_run_as_a_script(self):
        argv = ["touchpoints", "--like", "dockerfile"]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(touchpoints.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
