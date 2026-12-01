# python-kind: test
import pytest


def test_value():
    with pytest.raises(BaseException, match='x'):
        pass
