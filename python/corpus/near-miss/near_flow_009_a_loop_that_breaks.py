# python-kind: library
"""A loop with no end that breaks."""

__all__ = ["first_even"]

def first_even(numbers: list[int]) -> int:
    """Find the first even number.

    Args:
        numbers: The numbers.

    Returns:
        The first even number, or -1.
    """
    index = 0
    while True:
        if index >= len(numbers) or numbers[index] % 2 == 0:
            break
        index += 1
    return numbers[index] if index < len(numbers) else -1
