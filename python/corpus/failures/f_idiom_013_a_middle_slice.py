# python-kind: library
"""A sample that breaks PYT-IDIOM-013."""

__all__ = ["func"]

def func(text: object) -> object:
    """Do the sample.

    Args:
        text: The text.

    Returns:
        The result.
    """
    return text[1:4] == "abc"
