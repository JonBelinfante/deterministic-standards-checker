"""tools/release.sh refuses bad input before it touches git, make or GitHub (decision 019).

Only the checks that stop early are run here. The tag, push and release steps are run by hand against a clone
with a local remote and a stand-in `gh`, never against the real repository.
"""
import os
import shutil
import stat
import subprocess
import tempfile
import unittest

from tests.helpers import ROOT

SCRIPT = os.path.join(ROOT, "tools", "release.sh")
CANDIDATES = ("/opt/homebrew/bin/bash", "/usr/local/bin/bash", "/usr/bin/bash", "/bin/bash")


def is_bash_44_or_later(path):
    """The script needs Bash 5.0 (the baseline of the standard); macOS ships 3.2, so `bash` alone may be too old."""
    probe = subprocess.run([path, "-c", "echo $(( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] ))"],
                           capture_output=True, text=True, check=False)
    return probe.returncode == 0 and probe.stdout.strip().isdigit() and int(probe.stdout) >= 500


def find_bash():
    found = shutil.which("bash")
    for path in (found,) + CANDIDATES:
        if path and os.path.isfile(path) and is_bash_44_or_later(path):
            return path
    return None


BASH = find_bash()


@unittest.skipIf(BASH is None, "no Bash 5.0 or later on this machine (on macOS: brew install bash)")
class TheReleaseScriptStopsEarly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        stub = os.path.join(cls.folder.name, "gh")
        with open(stub, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nexit 0\n")  # stands in for gh, which CI and some machines do not have
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        cls.env = dict(os.environ, PATH=cls.folder.name + os.pathsep + os.environ["PATH"], RUN_LOG_DIR=cls.folder.name)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def run_script(self, *args):
        return subprocess.run([BASH, SCRIPT, *args], cwd=ROOT, env=self.env, capture_output=True, text=True, check=False)

    def test_help_exits_zero(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--tag TAG", result.stdout)

    def test_no_tag_is_a_usage_error(self):
        self.assertEqual(self.run_script().returncode, 2)

    def test_a_tag_without_v_is_a_usage_error(self):
        result = self.run_script("--tag", "0.2.0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("v and a version", result.stderr)

    def test_a_tag_that_is_not_the_version_is_refused(self):
        result = self.run_script("--tag", "v9.9.9", "--dry-run")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not 9.9.9", result.stderr)

    def test_unknown_option_and_missing_value_are_usage_errors(self):
        self.assertEqual(self.run_script("--bogus").returncode, 2)
        self.assertEqual(self.run_script("--tag").returncode, 2)


if __name__ == "__main__":
    unittest.main()
