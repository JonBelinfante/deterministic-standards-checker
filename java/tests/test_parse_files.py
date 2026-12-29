# python-kind: test
"""The development tool that parses every file under a folder (P-12)."""

import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import parse_files

GOOD = b"// java-kind: library\nclass A { }\n"
MAKEFILE = Path(__file__).resolve().parent.parent / "Makefile"


def run(folder):
    """Run the value.

    Args:
        folder: The folder.

    Returns:
        The result.
    """
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err):
        code = parse_files.run(Path(folder), out)
    return code, out.getvalue(), err.getvalue()


class Fixtures(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.top = Path(holder.name)
        self.root = self.top / "root"
        self.root.mkdir()

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def snapshot(self):
        return sorted(
            (
                path.relative_to(self.top).as_posix(),
                path.read_bytes() if path.is_file() else None,
            )
            for path in self.top.rglob("*")
        )


class Counts(Fixtures):
    """A helper class for the tests: counts."""

    def test_all_parse(self):
        self.put("a/B.java", GOOD)
        self.put("C.java", GOOD)
        code, out, _ = run(self.root)
        self.assertEqual(code, 0)
        self.assertEqual(out, "files: 2\nparsed: 2\nfailed: 0\nskipped: 0\n")

    def test_empty_folder(self):
        code, out, _ = run(self.root)
        self.assertEqual(
            (code, out), (0, "files: 0\nparsed: 0\nfailed: 0\nskipped: 0\n")
        )

    def test_other_files_are_ignored(self):
        self.put("notes.txt", b"not java {")
        self.put("A.java.txt", b"not java {")
        self.assertEqual(run(self.root)[1].splitlines()[0], "files: 0")

    def test_failures_are_named_with_state_and_kind(self):
        self.put("ok/A.java", GOOD)
        self.put("bad/Syntax.java", b"class A { int; }\n")
        self.put("bad/Bytes.java", b"class A { } \xff\n")
        self.put("bad/Newer.java", b"class A { void f() { int _ = 1; } }\n")
        code, out, _ = run(self.root)
        self.assertEqual(code, 1)
        self.assertEqual(
            out.splitlines()[3:],
            ["files: 4", "parsed: 1", "failed: 3", "skipped: 0"],
        )
        lines = out.splitlines()[:3]
        self.assertEqual(lines[0].split(": ")[0], "bad/Bytes.java")
        self.assertEqual(lines[0].split(": ")[1:], ["not-utf8", "encoding"])
        self.assertEqual(lines[1].split(": ")[0], "bad/Newer.java")
        self.assertEqual(lines[1].split(": ")[1:], ["newer", "newer"])
        self.assertEqual(lines[2].split(": ")[1:], ["not-parsed", "syntax"])

    def test_order_is_sorted(self):
        for name in ("z.java", "b/x.java", "a.java"):
            self.put(name, b"{")
        paths = [
            line.split(":")[0] for line in run(self.root)[1].splitlines()[:3]
        ]
        self.assertEqual(paths, ["a.java", "b/x.java", "z.java"])


class Safety(Fixtures):
    """A helper class for the tests: safety."""

    def test_nothing_is_written(self):
        self.put("A.java", GOOD)
        self.put("B.java", b"{")
        before = self.snapshot()
        run(self.root)
        self.assertEqual(self.snapshot(), before)

    def test_a_link_is_not_followed(self):
        outside = self.top / "outside"
        outside.mkdir()
        (outside / "O.java").write_bytes(b"{")
        self.put("A.java", GOOD)
        os.symlink(outside, self.root / "dir")
        os.symlink(outside / "O.java", self.root / "L.java")
        code, out, _ = run(self.root)
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines(),
            [
                "L.java: skipped: symbolic link",
                "dir: skipped: symbolic link",
                "files: 1",
                "parsed: 1",
                "failed: 0",
                "skipped: 2",
            ],
        )

    def test_only_files_under_the_folder_are_opened(self):
        (self.top / "outside.java").write_bytes(b"{")
        self.put("A.java", GOOD)
        opened = []
        real = Path.read_bytes

        def spy(path):
            opened.append(path)
            return real(path)

        with mock.patch.object(Path, "read_bytes", spy):
            run(self.root)
        self.assertEqual(opened, [self.root / "A.java"])

    def test_a_folder_that_is_missing_a_file_or_a_link(self):
        file = self.put("A.java", GOOD)
        link = self.top / "link"
        os.symlink(self.root, link)
        for bad in (self.top / "none", file, link):
            with self.subTest(bad=bad.name):
                code, out, err = run(bad)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("not a folder", err)

    def test_an_unreadable_file(self):
        self.put("A.java", GOOD)
        with mock.patch.object(
            Path, "read_bytes", side_effect=PermissionError(13, "denied")
        ):
            code, out, err = run(self.root)
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err, "A.java: denied\n")


class Entry(Fixtures):
    """A helper class for the tests: entry."""

    def test_main_prints_and_returns(self):
        self.put("A.java", b"{")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = parse_files.main([str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("A.java: not-parsed: syntax", out.getvalue())

    def test_the_make_target_runs_the_tool(self):
        text = MAKEFILE.read_text(encoding="utf-8")
        self.assertIn(
            "py-real:\n\t$(PYTHON) -B -m tools.parse_files $(REAL)", text
        )
        self.assertIn(".agent/real-files/proxy/java", text)
