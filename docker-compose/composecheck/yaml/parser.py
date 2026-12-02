# python-kind: library
"""The parser: the only entry point to the YAML subset (design 4.8).

It turns the bytes of a file into a tree, with the marks the checker
reports, or raises ParseError at the line and column where the file
leaves the subset. Supported: block mappings and sequences, plain,
single-quoted and double-quoted scalars, literal and folded block
scalars, flow collections over several lines, comments, a leading `---`,
anchors, aliases and merge keys (recorded, never resolved), and a second
document (recorded; only the first is read). Not supported, and an
error: tags, complex keys, multi-line quoted or plain block scalars, the
`...` end marker, and any nesting over 64 levels.
"""

from __future__ import annotations

__all__ = ["Document", "parse"]

from dataclasses import dataclass

from composecheck.yaml.block import read_node
from composecheck.yaml.cursor import (
    at_document_end,
    at_document_marker,
    BYTE_ORDER_MARK,
    Cursor,
    MARKER,
)
from composecheck.yaml.errors import ParseError
from composecheck.yaml.marks import Mark
from composecheck.yaml.tree import Mapping, Node

NO_END_MARKER = "the document end marker `...` is not supported"


@dataclass(frozen=True)
class Document:
    """A parsed file.

    Attributes:
        tree: The root node.
        marks: The marks, in the order they were read.
    """

    tree: Node
    marks: tuple[Mark, ...]


def _decode(data: bytes | str) -> str:
    # The text of the data, or the error at its first bad byte.
    if isinstance(data, str):
        return data
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        line = data.count(b"\n", 0, error.start) + 1
        column = error.start - (data.rfind(b"\n", 0, error.start) + 1) + 1
        raise ParseError(
            "the file is not valid UTF-8", line, column
        ) from error


def _empty(cur: Cursor) -> Document:
    # The document of a file with no content.
    return Document(Mapping(1, 1), tuple(cur.marks))


def parse(data: bytes | str) -> Document:
    """Parse one file.

    Args:
        data: The bytes or text of the file.

    Returns:
        The document.

    Raises:
        ParseError: At the first place the file leaves the supported
            subset.
    """
    text = _decode(data)
    cur = Cursor(text)
    # A byte-order mark is STRUCT-004's to report; it is skipped here.
    start = 1 if text.startswith(BYTE_ORDER_MARK) else 0
    if cur.scan_from(start) is None:
        return _empty(cur)
    early = _leading_marker(cur)
    if early is not None:
        return early
    _reject_document_end(cur)
    tree = read_node(cur, -1, 1, allow_compact=True)
    _check_after_document(cur)
    return Document(tree, tuple(cur.marks))


def _leading_marker(cur: Cursor) -> Document | None:
    # A `---` marker is skipped; the document is empty when nothing
    # follows it or a second document starts.
    if not at_document_marker(cur):
        return None
    cur.pos += len(MARKER)
    cur.end_of_value()
    if cur.next_content_line() is None:
        return _empty(cur)
    if at_document_marker(cur):
        _note_second_document(cur)
        return _empty(cur)
    return None


def _note_second_document(cur: Cursor) -> None:
    # Record that a second document starts here.
    line, column = cur.where()
    cur.marks.add(
        "document",
        line,
        column,
        "a second YAML document; only the first is read",
    )


def _reject_document_end(cur: Cursor) -> None:
    # An end marker cannot open the file.
    if at_document_end(cur):
        cur.error(NO_END_MARKER)


def _check_after_document(cur: Cursor) -> None:
    # Only a second document marker may follow the first document, and
    # it is noted, not read.
    if cur.next_content_line() is None:
        return
    if at_document_end(cur):
        cur.error(NO_END_MARKER)
    if at_document_marker(cur):
        _note_second_document(cur)
    else:
        cur.error("unexpected text after the document")
