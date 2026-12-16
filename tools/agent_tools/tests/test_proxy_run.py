# python-kind: test
"""Tests of proxy_run and the child process it starts."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import common
from tools.agent_tools import proxy_child
from tools.agent_tools import proxy_run

DETECTORS = (
    "def tabs(text):\n"
    "    lines = enumerate(text.splitlines(), 1)\n"
    "    return [n for n, line in lines if chr(9) in line]\n"
    "DETECTORS = {'TAB-001': tabs}\n"
)


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        (self.root / "detectors.py").write_text(DETECTORS, encoding="utf-8")
        self.entries: list[dict[str, str]] = []
        self.file("a.txt", b"\tone\ntwo\n\tthree\n")
        self.file("b.txt", b"\tfour\n")
        self.file("c.txt", b"none\n")

    def file(self, name: str, data: bytes, group: str = "proxy") -> None:
        (self.root / name).write_bytes(data)
        self.entries.append({
            "path": name, "set": group,
            "sha256": hashlib.sha256(data).hexdigest(),
        })

    def run_tool(self, sample: int = 2) -> tuple[int, str]:
        listed = json.dumps({"files": self.entries})
        (self.root / "files.json").write_text(listed, encoding="utf-8")
        out = io.StringIO()
        with (
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = proxy_run.main(
                ["--detectors", "detectors.py", "--files", "files.json",
                 "--seed", "7", "--sample", str(sample)],
                root=self.root,
            )
        return code, out.getvalue()


class Running(_Case):
    """What a run reports."""

    def test_the_hits_are_counted(self):
        code, out = self.run_tool()
        rule = json.loads(out)["rules"]["TAB-001"]
        self.assertEqual((code, rule["hits"], rule["files"]), (0, 3, 2))
        self.assertEqual(len(rule["sample"]), 2)

    def test_the_same_sample_on_every_run(self):
        first = self.run_tool()
        self.entries.reverse()
        self.assertEqual(self.run_tool(), first)

    def test_a_sample_larger_than_the_hits(self):
        out = self.run_tool(sample=50)[1]
        sample = json.loads(out)["rules"]["TAB-001"]["sample"]
        self.assertEqual(len(sample), 3)

    def test_a_file_that_is_not_text(self):
        self.file("d.txt", b"\xff\xfe\xff")
        out = self.run_tool()[1]
        self.assertEqual(json.loads(out)["unreadable"], ["d.txt"])


class Refusing(_Case):
    """What a run will not do."""

    def test_the_held_back_set_is_never_opened(self):
        self.entries.append(
            {"path": "not-there.txt", "set": "held-back", "sha256": "x"}
        )
        code, out = self.run_tool()
        self.assertEqual((code, json.loads(out)["files_run"]), (0, 3))

    def test_a_file_that_has_changed(self):
        (self.root / "a.txt").write_bytes(b"other\n")
        code, out = self.run_tool()
        self.assertEqual(code, 1)
        self.assertIn("a.txt: the file has changed", out)

    def test_a_file_that_is_missing(self):
        (self.root / "a.txt").unlink()
        code, out = self.run_tool()
        self.assertEqual(code, 1)
        self.assertIn("a.txt: the file is missing", out)

    def test_a_set_with_another_name(self):
        self.entries[0]["set"] = "other"
        self.assertEqual(self.run_tool()[0], 2)

    def test_a_list_in_another_form(self):
        self.entries = [{"path": "a.txt"}]
        self.assertEqual(self.run_tool()[0], 2)

    def test_detectors_that_fail(self):
        broken = "raise RuntimeError('broken')\n"
        (self.root / "detectors.py").write_text(broken, encoding="utf-8")
        self.assertEqual(self.run_tool()[0], 3)

    def test_detectors_that_print(self):
        noisy = "print('hello')\n" + DETECTORS
        (self.root / "detectors.py").write_text(noisy, encoding="utf-8")
        self.assertEqual(self.run_tool()[0], 3)


class TheChild(_Case):
    """The child process, run here so that it is measured."""

    def _child(self, *argv: str) -> dict[str, object]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            proxy_child.main(list(argv))
        return json.loads(out.getvalue())

    def test_hits_and_an_unreadable_file(self):
        (self.root / "bad.txt").write_bytes(b"\xff\xfe\xff")
        found = self._child(str(self.root / "detectors.py"), str(self.root),
                           "b.txt", "bad.txt")
        self.assertEqual(found, {
            "hits": {"TAB-001": [["b.txt", 1]]}, "unreadable": ["bad.txt"],
        })

    def test_a_detectors_file_that_is_not_python(self):
        with self.assertRaisesRegex(ImportError, "not a Python file"):
            self._child(str(self.root / "a.txt"), str(self.root))


class TheCommandLines(unittest.TestCase):
    """Both scripts run as modules."""

    def test_help(self):
        for name in ("proxy_run", "proxy_child"):
            path = proxy_run.CHILD.with_name(f"{name}.py")
            with (
                mock.patch.object(sys, "argv", [name, "--help"]),
                contextlib.redirect_stdout(io.StringIO()),
                self.assertRaisesRegex(SystemExit, "^0$"),
            ):
                runpy.run_path(str(path), run_name="__main__")

    def test_no_output_from_a_failed_child(self):
        done = common.Done(1, "")
        with (
            mock.patch.object(common, "run", return_value=done),
            self.assertRaisesRegex(common.CannotRunError, "no output"),
        ):
            proxy_run._run(Path("d.py"), [], Path())
