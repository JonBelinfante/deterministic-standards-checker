"""tools/plugin-installer.sh refuses bad input before it builds or installs anything (decision 019).

Only the early refusals are run here, with a stand-in `claude` that does nothing. The whole install, the repeat
install and the failure to list were run by hand against a stand-in `claude` and a scratch folder, never against
a real Claude Code install.
"""
import os
import stat
import subprocess
import tempfile
import unittest

from tests.helpers import ROOT
from tests.test_release_script import BASH

SCRIPT = os.path.join(ROOT, "tools", "plugin-installer.sh")


@unittest.skipIf(BASH is None, "no Bash 5.0 or later on this machine (on macOS: brew install bash)")
class ThePluginInstallerStopsEarly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        stub = os.path.join(cls.folder.name, "claude")
        with open(stub, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nexit 9\n")  # any call to claude would fail the test
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        cls.env = dict(os.environ, PATH=cls.folder.name + os.pathsep + os.environ["PATH"], RUN_LOG_DIR=cls.folder.name,
                       MARKETPLACE_ROOT=cls.folder.name)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def run_script(self, *args, cwd=ROOT):
        return subprocess.run([BASH, SCRIPT, *args], cwd=cwd, env=self.env, capture_output=True, text=True, check=False)

    def test_help_exits_zero(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("claude plugin list", result.stdout)

    def test_unknown_option_and_argument_are_usage_errors(self):
        self.assertEqual(self.run_script("--bogus").returncode, 2)
        self.assertEqual(self.run_script("extra").returncode, 2)

    def test_running_from_another_folder_is_a_usage_error_and_builds_nothing(self):
        result = self.run_script(cwd=self.folder.name)
        self.assertEqual(result.returncode, 2)
        self.assertIn("bash/ folder", result.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.folder.name, ".claude")))


if __name__ == "__main__":
    unittest.main()
