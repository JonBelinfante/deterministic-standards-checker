# python-kind: test
import pytest


def test_value(options):
    with pytest.raises(ValueError, **options):
        pass
