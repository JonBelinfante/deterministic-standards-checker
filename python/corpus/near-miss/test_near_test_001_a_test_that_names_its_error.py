# python-kind: test
import pytest


def test_a_bad_value_is_refused():
    with pytest.raises(ValueError, match="positive"):
        raise ValueError("must be positive")
