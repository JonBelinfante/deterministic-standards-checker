# python-kind: library
"""A sample that breaks PYT-IDIOM-002."""

__all__ = ["func"]

def func(name: object) -> object:
    """Do the sample.

    Args:
        name: The name.

    Returns:
        The result.
    """
    return "hello {}".format(name)
