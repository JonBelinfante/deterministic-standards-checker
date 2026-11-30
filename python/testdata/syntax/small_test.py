# python-kind: test
import unittest


class T(unittest.TestCase):
    def test_it(self):
        self.assertEqual(1 + 1, 2)
