# python-kind: test
from l04_retry_delays import delays


def test_the_wait_doubles():
    assert list(delays(4)) == [1.0, 2.0, 4.0, 8.0]


def test_the_wait_stops_at_the_ceiling():
    assert list(delays(4, ceiling=3.0)) == [1.0, 2.0, 3.0, 3.0]


def test_no_attempts_give_no_waits():
    assert not list(delays(0))
