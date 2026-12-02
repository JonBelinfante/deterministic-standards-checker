# python-kind: test
"""The checker's version (PRD AC10).

Three numbers, with a -dev suffix until the first release.
"""
import unittest

from dockerfilecheck.version import __version__


class TheVersion(unittest.TestCase):
    def test_it_is_three_numbers_with_an_optional_dev_suffix(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+(-dev)?$")


if __name__ == "__main__":
    unittest.main()
