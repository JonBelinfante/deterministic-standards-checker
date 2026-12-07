# python-kind: test
from l08_ranges import merge


def test_ranges_that_touch_are_joined():
    assert merge([(1, 3), (4, 6)]) == [(1, 6)]


def test_ranges_that_overlap_are_joined():
    assert merge([(5, 9), (1, 6)]) == [(1, 9)]


def test_ranges_that_are_apart_stay_apart():
    assert merge([(1, 2), (5, 6)]) == [(1, 2), (5, 6)]
