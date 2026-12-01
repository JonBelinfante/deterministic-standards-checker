# python-kind: library
"""A sample that breaks PYT-SEC-001."""

__all__ = ["func"]

import ssl as tls


def func(first: object, second: object, name: object, path: object) -> object:
    """Do the sample.

    Args:
        first: The first.
        second: The second.
        name: The name.
        path: The path.

    Returns:
        The result.
    """
    return tls._create_unverified_context()
