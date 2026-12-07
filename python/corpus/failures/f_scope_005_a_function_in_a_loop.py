# python-kind: library
"""A sample that breaks PYT-SCOPE-005."""

__all__ = ["func"]

def func(items: object, out: object) -> object:
    """Do the sample.

    Args:
        items: The items.
        out: The out.
    """
    for i in items:
        def inner() -> object:
            """Do the sample.

            Returns:
                The result.
            """
            return i
        out.append(inner)
