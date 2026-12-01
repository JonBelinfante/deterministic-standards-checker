# python-kind: test
from l02_small_cache import SmallCache
import pytest


def test_a_stored_value_is_read_back():
    cache = SmallCache(2)
    cache.put("a", 1)
    assert cache.get("a") == 1


def test_a_missing_key_gives_none():
    assert SmallCache(2).get("a") is None


def test_the_least_recently_used_entry_is_dropped():
    cache = SmallCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 1


def test_a_capacity_of_zero_is_refused():
    with pytest.raises(ValueError, match="above zero"):
        SmallCache(0)
