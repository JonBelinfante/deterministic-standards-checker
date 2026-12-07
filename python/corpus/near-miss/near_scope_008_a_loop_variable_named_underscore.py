# python-kind: library
"""A loop that does not use its variable."""

__all__ = ["repeat"]

def repeat(text: str, times: int) -> str:
    """Repeat a text.

    Args:
        text: The text.
        times: How many times.

    Returns:
        The text, repeated.
    """
    return "".join([text for _ in range(times)])
