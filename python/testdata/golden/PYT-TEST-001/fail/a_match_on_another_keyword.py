# python-kind: test
import pytest


def test_value():
    with pytest.raises(ValueError, other='x'):
        pass
