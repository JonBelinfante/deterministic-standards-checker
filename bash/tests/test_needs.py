# python-kind: test
"""Test that a missing tool is a skip locally and a failure in CI.

A tool a test needs: skip on a developer's machine when it is missing,
fail in CI (tests/helpers.py `need`, `needs`).

A pipeline that is green because a check was skipped says nothing. These
tests show the rule: a missing tool is a skip with its reason on a
developer's machine, and a failure that says where to install it in CI.
"""
import io
import os
import unittest
from unittest import mock

from tests.helpers import in_ci, need, needs


def run_class(cls) -> unittest.TestResult:
    """Run the tests of one class.

    Returns:
        The result.
    """
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(cls)
    return unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(
        suite
    )


def a_class_that_needs(found):
    """Make a test class that needs a tool.

    Args:
        found: Whether the tool was found.

    Returns:
        The class.
    """

    @needs(found, "a tool for the test")
    class Needing(unittest.TestCase):
        def test_one(self):
            pass

        def test_two(self):
            pass

    return Needing


class OnADevelopersMachine(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("CI", None)

    def test_a_tool_that_is_there_changes_nothing(self):
        self.assertIsNone(need(True, "x"))
        result = run_class(a_class_that_needs(True))
        self.assertEqual(
            (
                result.testsRun,
                len(result.skipped),
                len(result.errors),
                len(result.failures),
            ),
            (2, 0, 0, 0),
        )

    def test_a_missing_tool_is_a_skip_that_names_it(self):
        with self.assertRaises(unittest.SkipTest) as caught:
            need(False, "shfmt")
        self.assertIn("shfmt", str(caught.exception))

    def test_a_class_that_needs_a_missing_tool_is_skipped_whole(self):
        result = run_class(a_class_that_needs(None))
        self.assertEqual(len(result.skipped), 1)  # the class, once
        self.assertEqual((len(result.errors), len(result.failures)), (0, 0))
        self.assertIn("a tool for the test", result.skipped[0][1])


class InContinuousIntegration(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, {"CI": "true"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_ci_is_recognised(self):
        self.assertTrue(in_ci())
        with mock.patch.dict(os.environ):
            os.environ.pop("CI")
            self.assertFalse(in_ci())

    def test_a_tool_that_is_there_changes_nothing(self):
        self.assertIsNone(need(True, "x"))
        result = run_class(a_class_that_needs(True))
        self.assertEqual(
            (result.testsRun, len(result.skipped), len(result.errors)),
            (2, 0, 0),
        )

    def test_a_missing_tool_is_a_failure_that_says_where_to_install_it(self):
        with self.assertRaises(AssertionError) as caught:
            need(False, "shfmt")
        self.assertIn("shfmt", str(caught.exception))
        self.assertIn("required in CI", str(caught.exception))
        self.assertIn("ci.yml", str(caught.exception))

    def test_a_class_that_needs_a_missing_tool_fails_and_is_not_skipped(self):
        result = run_class(a_class_that_needs(None))
        self.assertEqual(len(result.skipped), 0)
        self.assertEqual(len(result.errors) + len(result.failures), 1)
