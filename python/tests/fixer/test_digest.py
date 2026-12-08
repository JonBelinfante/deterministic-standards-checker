# python-kind: test
import itertools
import subprocess
from unittest import mock

from tests.fixer.helpers import InFolder
from tools.fixer import common, digest


def _verdict(files, lines, rules=("LAY-005",)):
    places = itertools.product(range(files), rules, range(lines))
    return "".join(
        f"f{file:02}.py:{line}:1  PYT-{rule}  (P3)\n"
        f"  Found: long\n  Why: w\n  Fix: wrap\n"
        for file, rule, line in places)


class TheDigest(InFolder):
    """Tests of the digest."""

    def _run_on(self, output, *arguments, code=1):
        done = subprocess.CompletedProcess([], code, output, "boom")
        with mock.patch.object(common, "run", return_value=done):
            return self.call(digest.main, *arguments, "a.py")

    def _printed(self, output, *arguments):
        return self._run_on(output, *arguments)[1]

    def test_each_file_lists_its_rules_and_lines(self):
        code, out, _ = self._run_on("noise\n" + _verdict(1, 2))
        self.assertEqual(code, 0)
        self.assertEqual(
            out, "# LAY-005: long -> wrap\nf00.py\n  LAY-005: 0,1\n"
                 "total 2 in 1 files\n")

    def test_long_lists_are_cut_unless_all_is_asked(self):
        output = _verdict(61, 16)
        out = self._printed(output)
        self.assertIn(" +1\n", out)
        self.assertIn("... 1 more files", out)
        out = self._printed(output, "--all")
        self.assertNotIn("more files", out)
        self.assertIn(",15\n", out)

    def test_the_summary_counts_by_rule_and_by_file(self):
        output = _verdict(13, 1)
        out = self._printed(output, "--summary")
        self.assertIn("rules: LAY-005 13\n", out)
        self.assertIn("... 1 more files (--all)", out)
        out = self._printed(output, "--summary", "--all")
        self.assertNotIn("more files", out)

    def test_only_the_rules_asked_for_are_shown(self):
        output = _verdict(1, 1, ("LAY-005", "DOC-001"))
        out = self._printed(output, "--rules", "DOC-001")
        self.assertNotIn("LAY-005", out)
        self.assertIn("total 1 in 1 files", out)

    def test_no_verdict_is_exit_1(self):
        code, _, err = self._run_on("", code=3)
        self.assertEqual(code, 1)
        self.assertIn("digest: no verdict: boom", err)
