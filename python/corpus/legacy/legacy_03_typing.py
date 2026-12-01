# python-kind: library
"""Count words."""

__all__ = ["count"]

from typing import Dict, List, Optional


def count(words: List[str], stop: Optional[List[str]] = None) -> Dict[str, int]:
    """Count the words."""
    counts = {}
    for word in words:
        if stop is not None and word in stop:
            continue
        counts[word] = counts.get(word, 0) + 1
    return counts
