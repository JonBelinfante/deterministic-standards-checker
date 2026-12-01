# python-kind: test
import pytest


def test_value():
    with pytest.raises(Exception, match='x'):
        pass
