# python-kind: library
"""Catch two named errors."""

__all__ = ["read"]

def read(path: str) -> str:
    """Read a file.

    Args:
        path: The path.

    Returns:
        The text, or an empty string.
    """
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError):
        return ""
