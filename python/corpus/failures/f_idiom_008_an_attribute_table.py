# python-kind: library
"""A sample that breaks PYT-IDIOM-008."""

__all__ = ["func"]

def func(holder: object, key: object) -> object:
    """Do the sample.

    Args:
        holder: The holder.
        key: The key.

    Returns:
        The result.
    """
    return holder.table[key] if key in holder.table else 0
