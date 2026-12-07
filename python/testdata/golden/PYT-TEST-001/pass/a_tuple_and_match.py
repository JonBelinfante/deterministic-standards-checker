# python-kind: test
import pytest


def test_value():
    with pytest.raises((ValueError, KeyError), match='x'):
        pass
