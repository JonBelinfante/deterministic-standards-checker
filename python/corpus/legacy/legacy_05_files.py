# python-kind: library
"""Read and write text."""

__all__ = ["read", "write"]


def read(path):
    """Read a file."""
    f = open(path)
    text = f.read()
    f.close()
    return text


def write(path, text):
    """Write a file."""
    f = open(path, "w")
    f.write(text)
    f.close()
