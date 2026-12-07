# python-kind: library
"""Find files."""

__all__ = ["find"]

import os


def find(folder, suffix):
    """Find files with a suffix."""
    found = []
    for name in os.listdir(folder):
        if os.path.isfile(os.path.join(folder, name)) and name.endswith(suffix):
            found.append(os.path.join(folder, name))
    return found
