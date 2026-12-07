# python-kind: test
import pytest


def raises_value_error():
    with pytest.raises(ValueError, match='x'):
        int('x')
