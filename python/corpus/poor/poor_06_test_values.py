# python-kind: test
import pytest
def check_values():
    assert 1 == 1
    with pytest.raises(Exception):
        raise ValueError("x")
def test_print():
    print("hello")
