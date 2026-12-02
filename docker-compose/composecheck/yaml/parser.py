# python-kind: library
"""The parser: the only entry point to the YAML subset (design 4.8). Turns the bytes of a file into a tree, with the
marks the checker reports, or raises ParseError at the line and column where the file leaves the subset.

Supported: block mappings and sequences, plain, single-quoted and double-quoted scalars, literal and folded block
scalars, flow collections over several lines, comments, a leading `---`, anchors, aliases and merge keys (recorded,
never resolved), and a second document (recorded; only the first is read). Not supported, and an error: tags,
complex keys, multi-line quoted or plain block scalars, the `...` end marker, and any nesting over 64 levels.
"""

from __future__ import annotations

from dataclasses import dataclass

from composecheck.yaml.block import read_node
from composecheck.yaml.cursor import Cursor
from composecheck.yaml.errors import ParseError
from composecheck.yaml.marks import Mark
from composecheck.yaml.tree import Mapping


@dataclass(frozen=True)
class Document:
    tree: object  # Mapping, Sequence, Scalar or Alias
    marks: tuple[Mark, ...]


def _decode(data: bytes | str) -> str:
    if isinstance(data, str):
        return data
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        line = data.count(b"\n", 0, error.start) + 1
        column = error.start - (data.rfind(b"\n", 0, error.start) + 1) + 1
        raise ParseError("the file is not valid UTF-8", line, column)


def _empty(cur: Cursor) -> Document:
    return Document(Mapping(1, 1), tuple(cur.marks))


def parse(data: bytes | str) -> Document:
    """Parse one file. Raises ParseError at the first place the file leaves the supported subset."""
    text = _decode(data)
    cur = Cursor(text)
    # a byte-order mark is STRUCT-004's to report; it is skipped here
    start = 1 if text.startswith("﻿") else 0
    if cur.scan_from(start) is None:
        return _empty(cur)
    early = _leading_marker(cur)
    if early is not None:
        return early
    _reject_document_end(cur, text)
    tree = read_node(cur, -1, 1, allow_compact=True)
    _check_after_document(cur)
    return Document(tree, tuple(cur.marks))


def _leading_marker(cur: Cursor) -> Document | None:
    """A `---` marker is skipped; the document is empty when nothing follows it or a second document starts."""
    if not cur.at_document_marker():
        return None
    cur.pos += 3
    cur.end_of_value()
    if cur.next_content_line() is None:
        return _empty(cur)
    if cur.at_document_marker():
        _note_second_document(cur)
        return _empty(cur)
    return None


def _note_second_document(cur: Cursor) -> None:
    line, column = cur.where()
    cur.marks.add(
        "document",
        line,
        column,
        "a second YAML document; only the first is read"
    )


def _reject_document_end(cur: Cursor, text: str) -> None:
    p = cur.pos
    starts_line = p == 0 or text[p - 1] == "\n"
    if starts_line and text.startswith("...", p) and (
        p + 3 >= len(text) or text[p + 3] in " \t\n"
    ):
        cur.error("the document end marker `...` is not supported")


def _check_after_document(cur: Cursor) -> None:
    """Only a second document marker may follow the first document, and it is noted, not read."""
    if cur.next_content_line() is None:
        return
    if cur.at_document_end():
        cur.error("the document end marker `...` is not supported")
    if cur.at_document_marker():
        _note_second_document(cur)
    else:
        cur.error("unexpected text after the document")
