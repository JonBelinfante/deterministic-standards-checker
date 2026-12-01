# python-kind: library
"""A type alias."""

__all__ = ["swap"]

type Pair = tuple[int, int]


def swap(pair: Pair) -> Pair:
    """Swap the two numbers.

    Args:
        pair: The pair.

    Returns:
        The numbers in the other order.
    """
    return pair[1], pair[0]
