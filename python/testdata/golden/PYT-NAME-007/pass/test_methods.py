# python-kind: test
import unittest


class Check(unittest.TestCase):
    def setUp(self):
        self.value = 1

    def test_one(self):
        self.assertEqual(self.value, 1)
