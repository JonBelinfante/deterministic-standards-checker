# python-kind: test
import pytest


def test_value():
    with pytest.raises((ValueError, Exception), match='x'):
        pass
