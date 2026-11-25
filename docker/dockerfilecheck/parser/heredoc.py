"""Here-document bodies for RUN, COPY and ADD (decision 005; design 4.8). The body is data: a COPY body is never read as shell."""
from typing import Tuple

from .lines import LineReader
from .tree import Heredoc, Marker


def read_bodies(reader: LineReader, markers: Tuple[Marker, ...]) -> Tuple[Heredoc, ...]:
    """Take the body of each opener, in order, from the lines that follow the instruction."""
    found = []
    for marker in markers:
        body, body_line = reader.take_heredoc(marker.delimiter, marker.strip_tabs, marker.line, marker.column)
        found.append(Heredoc(marker.delimiter, body, marker.quoted, marker.strip_tabs, marker.line, marker.column, body_line))
    return tuple(found)
