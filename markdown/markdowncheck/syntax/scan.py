# python-kind: library
"""Reading a run of steps, for patterns that would otherwise nest."""

__all__ = ["run_end"]

import re


def run_end(step: re.Pattern[str], text: str, at: int) -> int:
    """Read one step after another, for as long as the step matches.

    Args:
        step: A pattern that never matches the empty string.
        text: The text to read.
        at: Where the first step would start.

    Returns:
        The index after the last step, or `at` when there is none.
    """
    while found := step.match(text, at):
        at = found.end()
    return at
