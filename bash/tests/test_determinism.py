# python-kind: test
"""Test determinism: the same inputs always give the same bytes.

Determinism (PRD section 10, AC1, AC2, AC4): the same inputs always give
the same bytes.

Each test runs the checker as a separate process, the way a user would,
and compares what it printed.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.helpers import ROOT, TESTDATA, read_bytes

SCRIPTS = {
    "good.sh": read_bytes(TESTDATA, "comfort", "hello.sh"),
    "bad.sh": b"f() {\n    echo $x \n}\nif true ;then\n  :\nfi\n",
    "Upper.sh": b"echo a\n",
    "sub/deep.sh": b"cat <<EOF\n$(date)\nEOF\n",
    "broken.sh": b"if a; then\n  :\n",
    "crlf.sh": b"echo a\r\necho $b\r\n",
}


def run(files, *, root, cwd=ROOT, env_extra=None, form="json"):
    """Run the checker as a separate process.

    Args:
        files: The files to check.
        root: The declared root.
        cwd: The folder to run in.
        env_extra: More environment variables.
        form: The output form.

    Returns:
        The finished process.
    """
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": ROOT}
    env.update(env_extra or {})
    cmd = [
        sys.executable,
        "-B",
        "-m",
        "bashcheck",
        "check",
        "--root",
        root,
        "--format",
        form,
    ]
    cmd += [str(Path(root, name)) for name in files]
    done = subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, check=False, timeout=600
    )
    return done.returncode, done.stdout, done.stderr


class SameBytes(unittest.TestCase):
    NAMES = sorted(SCRIPTS)

    @classmethod
    def setUpClass(cls):
        """Make the temporary folder the tests share."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = folder.name
        for name, data in SCRIPTS.items():
            path = Path(folder.name, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def check_scripts(self, files, **options):
        """Run the checker on files of the shared folder.

        Args:
            files: The files to check.
            **options: Other arguments of `run`; the shared folder is
                the root unless one is given.

        Returns:
            What `run` returns.
        """
        options.setdefault("root", self.folder)
        return run(files, **options)

    def baseline(self, form="json"):
        return self.check_scripts(self.NAMES, form=form)

    def test_the_run_is_meaningful(self):
        code, out, err = self.baseline()
        self.assertEqual((code, err), (1, b""))
        self.assertIn(b'"result": "fail"', out)
        self.assertIn(b"BSH-PRS-001", out)  # the broken file
        self.assertIn(b"BSH-PRS-002", out)  # the CRLF file

    def test_repeat_runs(self):  # AC1
        first = self.baseline()
        for _ in range(3):
            self.assertEqual(self.baseline(), first)

    def test_files_given_in_a_different_order(self):  # AC1
        self.assertEqual(
            self.check_scripts(list(reversed(self.NAMES))), self.baseline()
        )
        self.assertEqual(
            self.check_scripts(self.NAMES + self.NAMES[:2]), self.baseline()
        )  # and repeated paths

    def test_a_different_working_directory(self):  # AC2
        with tempfile.TemporaryDirectory() as elsewhere:
            self.assertEqual(
                self.check_scripts(self.NAMES, cwd=elsewhere), self.baseline()
            )

    def test_a_different_root_path_spelling(
        self,
    ):  # AC2: paths in the output are relative to the declared root
        code, out, _ = self.check_scripts(self.NAMES, root=self.folder + "/./")
        self.assertEqual((code, out), self.baseline()[:2])

    def test_different_locale_time_zone_and_hash_seed(self):  # AC2
        base = self.baseline()
        for extra in (
            {"LC_ALL": "C"},
            {"LC_ALL": "en_GB.UTF-8", "LANG": "en_GB.UTF-8"},
            {"LC_ALL": "tr_TR.UTF-8"},
            {"TZ": "Asia/Tokyo"},
            {"TZ": "America/Los_Angeles"},
            {"PYTHONHASHSEED": "0"},
            {"PYTHONHASHSEED": "1"},
            {"PYTHONHASHSEED": "987654"},
            {"PYTHONIOENCODING": "ascii"},
            {
                "HOSTNAME": "elsewhere",
                "USER": "someone",
                "HOME": "/nonexistent",
            },
        ):
            with self.subTest(env=extra):
                self.assertEqual(
                    self.check_scripts(self.NAMES, env_extra=extra), base
                )

    def test_text_form_too(self):
        base = self.baseline("text")
        self.assertEqual(
            self.check_scripts(list(reversed(self.NAMES)), form="text"), base
        )
        self.assertEqual(
            self.check_scripts(
                self.NAMES,
                form="text",
                env_extra={"LC_ALL": "C", "PYTHONHASHSEED": "7"},
            ),
            base,
        )
        self.assertEqual(base[0], 1)


class LineEndingsAndEncodings(unittest.TestCase):
    """AC4: documented, tested handling, not accident."""

    def findings(self, raw):
        with tempfile.TemporaryDirectory() as folder:
            with open(str(Path(folder, "t.sh")), "wb") as handle:
                handle.write(raw)
            code, out, _ = run(["t.sh"], root=folder)

        return code, [
            (
                finding["rule"],
                finding["location"]["line"],
                finding["location"]["column"],
            )
            for finding in json.loads(out)["files"][0]["findings"]
            if finding["rule"].split("-")[1]
            in ("PRS", "WSP", "FMT", "LAY", "BAN", "QUO")
        ]  # the other families need a whole script

    def test_crlf_is_reported_once_and_does_not_hide_other_findings(self):
        code, found = self.findings(b"echo a\r\necho $b\r\n")
        self.assertEqual(code, 1)
        self.assertIn(("BSH-PRS-002", 1, 7), found)
        self.assertIn(("BSH-QUO-001", 2, 6), found)

    def test_byte_order_mark(self):
        _, found = self.findings(b"\xef\xbb\xbfecho a\n")
        self.assertEqual(found, [("BSH-PRS-002", 1, 1)])

    def test_invalid_utf8_fails_under_its_own_rules(self):
        _, found = self.findings(b"echo ok\necho \xff\n")
        self.assertEqual(
            sorted(found), [("BSH-PRS-001", 2, 6), ("BSH-PRS-002", 2, 6)]
        )

    def test_no_final_newline(self):
        _, found = self.findings(b"echo a")
        self.assertEqual(found, [("BSH-PRS-002", 1, 7)])

    def test_the_same_script_with_lf_and_crlf_differs_only_by_prs_002(self):
        _, lf = self.findings(b"f() {\n    echo $x\n}\n")
        _status, crlf = self.findings(b"f() {\r\n    echo $x\r\n}\r\n")
        self.assertEqual(
            [found for found in crlf if found[0] != "BSH-PRS-002"], lf
        )
