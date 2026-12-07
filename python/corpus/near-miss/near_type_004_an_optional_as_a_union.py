# python-kind: library
"""An optional value written as a union."""

__all__ = ["length"]

def length(text: str | None) -> int:
    """Give the length of a text.

    Args:
        text: The text, or None.

    Returns:
        The length, or zero for None.
    """
    return 0 if text is None else len(text)
