# python-kind: library
"""Hide the cause on purpose."""

__all__ = ["number"]

def number(text: str) -> int:
    """Turn text into a number.

    Args:
        text: The text.

    Returns:
        The number.

    Raises:
        ValueError: The text is not a number.
    """
    try:
        return int(text)
    except ValueError:
        raise ValueError("not a number") from None
