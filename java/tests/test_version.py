# python-kind: test
import sys
import unittest

import javacheck
from javacheck import version


class TheVersion(unittest.TestCase):
    def test_the_version_is_three_numbers(self):
        self.assertRegex(version.__version__, r"^\d+\.\d+\.\d+$")

    def test_the_checker_runs_on_python_3_12_or_later(self):
        self.assertGreaterEqual(sys.version_info[:2], (3, 12))

    def test_the_package_exports_nothing(self):
        self.assertEqual(javacheck.__all__, [])
