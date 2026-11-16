"""The parser: the only entry point to the YAML subset (design 4.8). Turns the bytes of a file into a tree, with the
marks the checker reports, or raises ParseError at the line and column where the file leaves the subset.

Supported: block mappings and sequences, plain, single-quoted and double-quoted scalars, literal and folded block
scalars, flow collections over several lines, comments, a leading `---`, anchors, aliases and merge keys (recorded,
never resolved), and a second document (recorded; only the first is read). Not supported, and an error: tags,
complex keys, multi-line quoted or plain block scalars, the `...` end marker, and any nesting over 64 levels.
"""
from dataclasses import dataclass
from typing import Tuple, Union

from .block import read_node
from .cursor import Cursor
from .errors import ParseError
from .marks import Mark
from .tree import Mapping


@dataclass(frozen=True)
class Document:
    tree: object  # Mapping, Sequence, Scalar or Alias
    marks: Tuple[Mark, ...]


def _decode(data: Union[bytes, str]) -> str:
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


def parse(data: Union[bytes, str]) -> Document:
    """Parse one file. Raises ParseError at the first place the file leaves the supported subset."""
    text = _decode(data)
    cur = Cursor(text)
    start = 1 if text.startswith("﻿") else 0  # a byte-order mark is STRUCT-004's to report; it is skipped here
    if cur.scan_from(start) is None:
        return _empty(cur)
    if cur.at_document_marker():
        cur.pos += 3
        cur.end_of_value()
        if cur.next_content_line() is None:
            return _empty(cur)
        if cur.at_document_marker():
            line, column = cur.where()
            cur.marks.add("document", line, column, "a second YAML document; only the first is read")
            return _empty(cur)
    p = cur.pos
    starts_line = p == 0 or text[p - 1] == "\n"
    if starts_line and text.startswith("...", p) and (p + 3 >= len(text) or text[p + 3] in " \t\n"):
        cur.error("the document end marker `...` is not supported")
    tree = read_node(cur, -1, 1, allow_compact=True)
    if cur.next_content_line() is not None:
        if cur.at_document_end():
            cur.error("the document end marker `...` is not supported")
        if cur.at_document_marker():
            line, column = cur.where()
            cur.marks.add("document", line, column, "a second YAML document; only the first is read")
        else:
            cur.error("unexpected text after the document")
    return Document(tree, tuple(cur.marks))
