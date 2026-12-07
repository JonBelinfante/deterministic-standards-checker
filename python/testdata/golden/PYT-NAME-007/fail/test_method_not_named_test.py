# python-kind: test
import unittest


class Check(unittest.TestCase):
    def one(self):
        self.assertEqual(1, 1)
