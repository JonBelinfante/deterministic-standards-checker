# python-kind: library
"""Split an arithmetic expression into tokens."""

__all__ = ["Token", "tokenise"]

import re
from typing import NamedTuple

PATTERN = re.compile(r"\s*(?:(\d+\.?\d*)|(.))")


class Token(NamedTuple):
    """One token of an expression.

    Attributes:
        kind: `number` or `symbol`.
        text: The text of the token.
    """

    kind: str
    text: str


def tokenise(expression: str) -> list[Token]:
    """Split an expression into numbers and symbols.

    Args:
        expression: The text of the expression.

    Returns:
        The tokens, in order, with no white space.
    """
    found = []
    for match in PATTERN.finditer(expression):
        number, symbol = match.groups()
        if number:
            found.append(Token("number", number))
        elif symbol and not symbol.isspace():
            found.append(Token("symbol", symbol))
    return found
