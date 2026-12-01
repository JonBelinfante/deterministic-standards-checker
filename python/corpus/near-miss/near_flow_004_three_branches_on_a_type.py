# python-kind: library
"""Three tests of a type."""

__all__ = ["kind"]

def kind(value: object) -> str:
    """Name the kind of a value.

    Args:
        value: The value.

    Returns:
        The name of the kind.
    """
    if isinstance(value, int):
        return "int"
    if isinstance(value, str):
        return "str"
    if isinstance(value, bytes):
        return "bytes"
    return "other"
