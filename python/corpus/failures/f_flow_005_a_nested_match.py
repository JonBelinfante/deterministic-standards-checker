# python-kind: library
"""A sample that breaks PYT-FLOW-005."""

__all__ = ["func"]

def func(name: object, other: object) -> None:
    """Do the sample.

    Args:
        name: The name.
        other: The other.
    """
    match name:
        case _:
            match other:
                case 1:
                    pass
