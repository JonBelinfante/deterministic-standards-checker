# python-kind: library
"""A hash that guards nothing."""

__all__ = ["etag"]

import hashlib


def etag(data: bytes) -> str:
    """Make a short tag for a cache.

    Args:
        data: The bytes.

    Returns:
        A tag.
    """
    return hashlib.md5(data, usedforsecurity=False).hexdigest()
