# python-kind: library
"""Write an amount of money for people to read."""

__all__ = ["Money", "format_money"]

from dataclasses import dataclass
from decimal import Decimal

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Money:
    """An amount in one currency.

    Attributes:
        amount: The amount.
        currency: The three-letter code of the currency.
    """

    amount: Decimal
    currency: str


def format_money(money: Money) -> str:
    """Write an amount with two decimals and its currency.

    Args:
        money: The amount to write.

    Returns:
        Text such as `12.50 GBP`.
    """
    rounded = money.amount.quantize(CENT)
    return f"{rounded} {money.currency}"
