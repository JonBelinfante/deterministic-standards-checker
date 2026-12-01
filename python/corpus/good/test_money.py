# python-kind: test
from decimal import Decimal

from l06_money import Money, format_money


def test_two_decimals_are_written():
    assert format_money(Money(Decimal("12.5"), "GBP")) == "12.50 GBP"


def test_extra_decimals_are_rounded():
    assert format_money(Money(Decimal("1.005"), "EUR")) == "1.00 EUR"
