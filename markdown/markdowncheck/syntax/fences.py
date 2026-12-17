# python-kind: library
"""Fenced code blocks, of backticks and of tildes."""

__all__ = ["OpenFence", "opening"]

import re

from markdowncheck.syntax import tree
from markdowncheck.syntax.cursor import Cursor

_OPENING = re.compile(r"`{3,}+|~{3,}+", re.ASCII)
_CLOSING = re.compile(r"(?P<run>`{3,}+|~{3,}+)[ \t]*+\Z", re.ASCII)


class OpenFence:
    """A fenced code block that is still taking lines.

    Attributes:
        done: True once the closing fence has been read. A block that is
            never closed runs to the end of its container.
    """

    def __init__(self, cursor: Cursor, run: str, info: str) -> None:
        """Open the block at its opening fence.

        Args:
            cursor: The line of the opening fence.
            run: The backticks or tildes of the fence.
            info: The info string, without the spaces around it.
        """
        self._indent, at = cursor.indent()
        self._line = cursor.line
        self._column = at + 1
        self._run = run
        self._info = info
        self._lines: list[tree.Line] = []
        self.done = False

    def _closes(self, cursor: Cursor) -> bool:
        at = cursor.block_start()
        if at is None:
            return False
        fence = _CLOSING.match(cursor.text, at)
        # A run of the same character, at least as long as the opening.
        return fence is not None and fence["run"].startswith(self._run)

    def feed(self, cursor: Cursor) -> bool:
        """Take the next line, which is content or the closing fence.

        Args:
            cursor: The line, read as far as the block's container.

        Returns:
            True: an open fence takes every line.
        """
        if self._closes(cursor):
            self.done = True
        else:
            self._lines.append(cursor.past(self._indent).remainder())
        return True

    def finish(self) -> tree.CodeBlock:
        """Give the block as it stands.

        Returns:
            The code block, with the lines it has taken.
        """
        return tree.CodeBlock(
            self._line,
            self._column,
            tree.FENCED,
            self._run[0],
            self._info,
            tuple(self._lines),
        )


def opening(cursor: Cursor) -> OpenFence | None:
    """Read an opening code fence.

    Args:
        cursor: The line, read as far as the start of the block.

    Returns:
        The open block, or None when the line opens no fence.
    """
    at = cursor.block_start()
    if at is None:
        return None
    fence = _OPENING.match(cursor.text, at)
    if fence is None:
        return None
    run = fence.group()
    info = cursor.text[fence.end() :].strip(" \t")
    # The info string of a backtick fence holds no backtick.
    if run.startswith("`") and "`" in info:
        return None
    return OpenFence(cursor, run, info)
