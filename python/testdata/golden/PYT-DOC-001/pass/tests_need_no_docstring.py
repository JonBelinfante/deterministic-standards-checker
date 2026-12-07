# python-kind: test
import unittest


def test_one():
    assert 1


class Check(unittest.TestCase):
    def setUp(self):
        pass

    def test_two(self):
        pass

    def helper(self):
        pass


class TestThing:
    def check(self):
        pass
