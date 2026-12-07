# python-kind: library
"""Here-document bodies for RUN, COPY and ADD.

See decision 005 and design 4.8. The body is data: a COPY body is never
read as shell.
"""

from __future__ import annotations

__all__ = ["read_bodies"]

from dockerfilecheck.parser.lines import LineReader
from dockerfilecheck.parser.tree import Heredoc, Marker


def read_bodies(
    reader: LineReader, markers: tuple[Marker, ...]
) -> tuple[Heredoc, ...]:
    """Take the body of each opener, in order.

    The bodies are in the lines that follow the instruction.

    Args:
        reader: The reader of the lines.
        markers: The openers found in the instruction.

    Returns:
        The here-documents.
    """
    found = []
    for marker in markers:
        body, body_line = reader.take_heredoc(
            marker.delimiter,
            marker.line,
            marker.column,
            strip_tabs=marker.strip_tabs,
        )
        found.append(
            Heredoc(
                marker.delimiter,
                body,
                marker.quoted,
                marker.strip_tabs,
                marker.line,
                marker.column,
                body_line,
            )
        )
    return tuple(found)
