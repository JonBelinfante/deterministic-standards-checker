# python-kind: library
"""Load YAML safely."""

__all__ = ["load"]

import yaml


def load(text: str) -> object:
    """Read YAML text.

    Args:
        text: The text.

    Returns:
        The data.
    """
    return yaml.safe_load(text)
