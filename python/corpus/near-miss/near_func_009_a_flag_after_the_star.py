# python-kind: library
"""A flag that is keyword-only."""

__all__ = ["save"]

def save(path: str, *, overwrite: bool = False) -> bool:
    """Say whether a file would be saved.

    Args:
        path: The path.
        overwrite: Whether to replace a file.

    Returns:
        True when it would be saved.
    """
    return overwrite or not path
