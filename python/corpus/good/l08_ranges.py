# python-kind: library
"""Join ranges of whole numbers that touch or overlap."""

__all__ = ["merge"]

from collections.abc import Iterable


def merge(ranges: Iterable[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge ranges that touch or overlap.

    Args:
        ranges: Pairs of the first and the last number of a range.

    Returns:
        The merged ranges, in order.
    """
    merged: list[tuple[int, int]] = []
    for first, last in sorted(ranges):
        if merged and first <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], last))
        else:
            merged.append((first, last))
    return merged
