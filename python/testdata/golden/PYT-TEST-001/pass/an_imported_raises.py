# python-kind: test
from pytest import raises


def test_value():
    with raises(ValueError, match='x'):
        pass
