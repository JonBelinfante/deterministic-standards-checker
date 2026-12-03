# python-kind: test
"""Test the developer's test log (tools/test_log.py).

The developer's test log (`make py-test-log`, tools/test_log.py): it
keeps the output and keeps the exit status.
"""
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools import test_log


def make_case(passes):
    """Make a test case that passes or fails.

    A test case made here, not at module level, so that the suite never
    collects the one that fails.

    Args:
        passes: Whether the case passes.

    Returns:
        The test case.
    """

    class Case(unittest.TestCase):
        pass

    if passes:
        Case.test_it_passes = lambda self: None
    else:
        Case.test_it_fails = lambda self: self.fail("on purpose")
    return Case


Passes, Fails = True, False


def run_on(passes):
    """Run tools.test_log on one test case, in a folder of its own.

    Run tools.test_log on one test case, in a folder of its own. Returns
    the exit status and the two log files.

    Args:
        passes: Whether the case passes.

    Returns:
        The exit status and the two log files.
    """
    with tempfile.TemporaryDirectory() as folder:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(
            make_case(passes)
        )
        with mock.patch.object(
            unittest.defaultTestLoader, "discover", return_value=suite
        ):
            with (
                mock.patch("sys.stdout"),
                mock.patch("sys.argv", ["test_log", folder]),
            ):
                code = test_log.main()
        names = sorted(os.listdir(folder))
        texts = {}
        for name in names:
            with open(str(Path(folder, name)), encoding="utf-8") as handle:
                texts[name] = handle.read()
    return code, names, texts


class TheTestLog(unittest.TestCase):
    def test_a_passing_run_is_exit_0_and_is_logged(self):
        code, _names, texts = run_on(Passes)
        self.assertEqual(code, 0)
        log = texts["py-test-latest.log"]
        self.assertIn("test_it_passes", log)
        self.assertIn("exit status: 0", log)

    def test_a_failing_run_is_exit_1_and_the_failure_is_in_the_log(self):
        code, _names, texts = run_on(Fails)
        self.assertEqual(code, 1)
        log = texts["py-test-latest.log"]
        self.assertIn("FAIL: test_it_fails", log)
        self.assertIn("on purpose", log)
        self.assertIn("exit status: 1", log)

    def test_the_log_is_named_by_the_time_and_copied_to_latest(self):
        _code, names, texts = run_on(Passes)
        stamped = [name for name in names if name != "py-test-latest.log"]
        self.assertEqual(len(stamped), 1)
        self.assertRegex(stamped[0], r"^py-test-\d{8}T\d{6}Z\.log$")
        self.assertEqual(texts[stamped[0]], texts["py-test-latest.log"])

    def test_the_log_begins_with_when_it_started_and_what_ran_it(self):
        _code, _names, texts = run_on(Passes)
        head = texts["py-test-latest.log"].splitlines()[:3]
        self.assertRegex(
            head[0], r"^started: \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
        )
        self.assertTrue(head[1].startswith("python: 3."))
        self.assertTrue(head[2].startswith("checker: bash-check "))
