# python-kind: library
"""Two contexts in one with."""

__all__ = ["copy"]

def copy(source: str, target: str) -> None:
    """Copy a file.

    Args:
        source: The file to read.
        target: The file to write.
    """
    with open(source, "rb") as src, open(target, "wb") as out:
        out.write(src.read())
