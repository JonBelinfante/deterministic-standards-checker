# python-kind: test
"""Safety (A-4; PRD AC3, AC8, AC12): the input is data and never runs.

A file is read and parsed. It is never run, imported, built or followed,
nothing is opened but the named files, a suppression comment is not a
waiver, a hostile pattern is only compiled, and there is no network.
"""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import socket
import tempfile
import time
import unittest
from unittest import mock

from pythoncheck import cli

TRAP = "trap-was-run"
HOSTILE = (
    "# python-kind: library\n"
    "import os\n"
    "import re\n"
    f"os.system('touch {TRAP}')\n"
    f"open('{TRAP}', 'w').write('x')\n"
    "raise SystemExit(7)\n"
    "PATTERN = re.compile(r'(a+)+$')\n"
    "TEXT = 'a' * 100 + 'b'\n"
    "RESULT = PATTERN.match(TEXT)\n"
)


class WithFolder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, name: str, text: str) -> None:
        (self.root / name).write_text(text, encoding="utf-8")

    def run_check(self, *names: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", str(self.root), "--format", "json",
                *names]
        return cli.main(argv, out=out, err=err), out.getvalue(), err.getvalue()

    def snapshot(self) -> dict[str, str]:
        return {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(self.root.iterdir())}


class TheInputIsInert(WithFolder):
    """The file is read as data."""

    def test_nothing_in_the_file_is_run(self):
        self.write("a.py", HOSTILE)
        code, out, _ = self.run_check("a.py")
        self.assertEqual(code, 1)
        self.assertFalse((self.root / TRAP).exists())
        self.assertIn("PYT-RE-006", out)

    def test_no_file_is_created_changed_or_deleted(self):
        self.write("a.py", HOSTILE)
        self.write("b.py", "# python-kind: library\nVALUE = 1\n")
        before = self.snapshot()
        self.run_check("a.py", "b.py")
        self.assertEqual(before, self.snapshot())

    def test_a_hostile_pattern_is_compiled_and_never_matched(self):
        self.write("a.py", "# python-kind: library\nimport re\n"
                   "PATTERN = re.compile(r'(a+)+$')\n")
        start = time.monotonic()
        code, out, _ = self.run_check("a.py")
        self.assertEqual(code, 1)
        self.assertLess(time.monotonic() - start, 5)
        self.assertIn("PYT-RE-006", out)

    def test_an_import_is_not_followed(self):
        self.write("a.py", "# python-kind: library\nimport helper\n"
                   "VALUE = helper.VALUE\n")
        self.write("helper.py", f"open('{TRAP}', 'w').write('x')\n")
        self.run_check("a.py")
        self.assertFalse((self.root / TRAP).exists())

    def test_only_the_named_files_are_read(self):
        self.write("a.py", "# python-kind: library\nVALUE = 1\n")
        self.write("other.py", "# python-kind: library\nVALUE = 2\n")
        opened: list[str] = []
        real = Path.read_bytes

        def spy(path: Path) -> bytes:
            opened.append(path.name)
            return real(path)

        with mock.patch.object(Path, "read_bytes", spy):
            self.run_check("a.py")
        self.assertEqual(opened, ["a.py"])

    def test_there_is_no_network(self):
        self.write("a.py", HOSTILE)
        refuse = AssertionError("network")
        with contextlib.ExitStack() as stack:
            for name in ("socket", "create_connection"):
                stack.enter_context(
                    mock.patch.object(socket, name, side_effect=refuse))
            code = self.run_check("a.py")[0]
        self.assertEqual(code, 1)


class ASuppressionIsNotAWaiver(WithFolder):
    """A comment never hides a finding."""

    def test_a_comment_that_asks_for_silence_changes_nothing(self):
        plain = "# python-kind: library\nVALUE = None == None\n"
        quiet = ("# python-kind: library\n"
                 "VALUE = None == None  # noqa: IDIOM-004\n")
        self.write("a.py", plain)
        self.write("b.py", quiet)
        out = self.run_check("a.py", "b.py")[1]
        files = {item["path"]: item for item in json.loads(out)["files"]}
        plain_rules = {item["rule"] for item in files["a.py"]["findings"]}
        quiet_rules = {item["rule"] for item in files["b.py"]["findings"]}
        self.assertIn("PYT-IDIOM-004", plain_rules)
        self.assertLessEqual(plain_rules, quiet_rules)

    def test_every_form_of_suppression_is_a_finding_of_its_own(self):
        self.write("a.py", "# python-kind: library\n"
                   "VALUE = 1  # type: ignore\n"
                   "OTHER = 2  # pylint: disable=all\n")
        out = self.run_check("a.py")[1]
        rules = {item["rule"] for item in
                 json.loads(out)["files"][0]["findings"]}
        self.assertIn("PYT-CMT-001", rules)
