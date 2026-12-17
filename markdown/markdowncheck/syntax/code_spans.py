# python-kind: library
"""Code spans: a run of backticks, closed by a run of the same length.

Backslash escapes do not work inside a code span, so the closing run is
looked for in the text as written. The runs are indexed by length once,
so that many runs that are never closed do not each search the rest of
the text.
"""

__all__ = ["CodeSpans"]

import bisect
import re

_RUN = re.compile(r"`++", re.ASCII)


class CodeSpans:
    """The runs of backticks in one text."""

    def __init__(self, text: str) -> None:
        """Index the runs of a text.

        Args:
            text: The content of a paragraph or a heading.
        """
        self._text = text
        self._starts: dict[int, list[int]] = {}
        for run in _RUN.finditer(text):
            length = run.end() - run.start()
            self._starts.setdefault(length, []).append(run.start())

    def read(self, at: int) -> tuple[int, bool]:
        """Read the code span that a run of backticks would open.

        Args:
            at: The index of a backtick that is not escaped, with no
                backtick before it that is not escaped.

        Returns:
            The index after the closing run and True, or the index after
            the opening run and False when nothing closes it.
        """
        opened = _RUN.match(self._text, at).end()
        length = opened - at
        starts = self._starts.get(length, [])
        index = bisect.bisect_left(starts, opened)
        if index == len(starts):
            return opened, False
        return starts[index] + length, True
