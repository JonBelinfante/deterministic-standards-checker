# python-kind: library
"""Read bytes."""

__all__ = ["read_bytes"]

def read_bytes(path: str) -> bytes:
    """Read a file as bytes.

    Args:
        path: The path.

    Returns:
        The bytes.
    """
    with open(path, "rb") as handle:
        return handle.read()
