# python-kind: test
import unittest


class Check(unittest.TestCase):
    def helper(self):
        self.fail('no')
