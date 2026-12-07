# python-kind: test
"""A sample that breaks PYT-TEST-001."""

import pytest


def test_value() -> None:
    """Do the sample."""
    with pytest.raises(ValueError, other="x"):
        pass
