# python-kind: library
"""Block structure: mappings and sequences by indentation, and the nodes that hang from them (design 4.8).

Each function is entered with the cursor on the first character of its node. A container reads its entries while
the lines stay at its indentation, and leaves the cursor on the first line it does not own (see Cursor.next_content_line).
"""

from __future__ import annotations

from composecheck.yaml.cursor import Cursor
from composecheck.yaml.flow import read_flow
from composecheck.yaml.scalars import (
    read_block_scalar,
    read_name,
    read_plain_block,
    read_quoted,
)
from composecheck.yaml.tree import Alias, Mapping, Scalar, Sequence

_BLANK_AFTER = ("", " ", "\t", "\n")


def _is_dash(cur: Cursor) -> bool:
    return cur.char() == "-" and cur.char(cur.pos + 1) in _BLANK_AFTER


def _find_colon(cur: Cursor) -> int | None:
    """The position of a `: ` (or a colon at the end of the line) on this line, before any comment."""
    text = cur.text
    start = cur.pos
    i = start
    while i < cur.size and text[i] != "\n":
        if _starts_comment(text, i, start):
            return None
        if _is_colon_here(cur, i):
            return i
        i += 1
    return None


def _starts_comment(text: str, i: int, start: int) -> bool:
    return text[i] == "#" and i > start and text[i - 1] in " \t"


def _is_colon_here(cur: Cursor, i: int) -> bool:
    """A `:` followed by a blank or the end of the line."""
    return cur.text[i] == ":" and (
        i + 1 >= cur.size or cur.text[i + 1] in " \t\n"
    )


def read_key(cur: Cursor) -> Scalar:
    """A mapping key. Leaves the cursor on the colon after it."""
    start = cur.pos
    line, column = cur.where()
    c = cur.char()
    _reject_key_start(cur, c, start)
    if c in ("'", '"'):
        value, style = read_quoted(cur, c)
        cur.skip_spaces()
        if cur.char() != ":":
            cur.error("expected ':' after the key")
        return Scalar(line, column, value, style)
    i = _plain_key_end(cur, start)
    if cur.char(i) != ":":
        cur.error("expected ':' after the key", i)
    value = cur.text[start:i].rstrip(" \t")
    if not value:
        cur.error("expected a key")
    cur.pos = i
    return Scalar(line, column, value, "plain")


def _reject_key_start(cur: Cursor, c: str, start: int) -> None:
    """A key cannot be a complex key, an anchor, alias or tag, a dash, or start with a flow or special character."""
    if c == "?" and cur.char(start + 1) in _BLANK_AFTER:
        cur.error("complex keys are not supported")
    if c in ("&", "*", "!"):
        cur.error("anchors, aliases and tags cannot be used on a key")
    if _is_dash(cur) or c in ",]}[{%@`|>":
        cur.error("expected a key")


def _plain_key_end(cur: Cursor, start: int) -> int:
    """Where a plain key ends: at its `:` followed by a blank, at a ` #` comment, or at the end of the line."""
    i = start
    text = cur.text
    while i < cur.size and text[i] != "\n":
        if text[i] == ":" and cur.char(i + 1) in _BLANK_AFTER:
            break
        if text[i] == "#" and i > start and text[i - 1] in " \t":
            break
        i += 1
    return i


def _read_entry(cur: Cursor, node: Mapping, indent: int, depth: int) -> None:
    """One `key: value` of a block mapping."""
    key_start = cur.pos
    key = read_key(cur)
    if key.value in node:
        cur.error(f"duplicate key {key.value!r}", key_start)
    if key.style == "plain" and key.value == "<<":
        cur.marks.add("merge", key.line, key.column, "merge key")
    cur.pos += 1  # the colon
    value = read_node(
        cur, indent, depth + 1, allow_compact=False, same_indent_sequence=True
    )
    node.add(key, value)


def read_mapping(cur: Cursor, indent: int, depth: int) -> Mapping:
    cur.enter(depth)
    line, column = cur.where()
    node = Mapping(line, column)
    while True:
        _read_entry(cur, node, indent, depth)
        nxt = cur.next_content_line()
        if nxt is None or cur.at_document_boundary() or nxt < indent:
            return node
        if nxt > indent:
            cur.error("bad indentation")


def read_sequence(cur: Cursor, indent: int, depth: int) -> Sequence:
    cur.enter(depth)
    line, column = cur.where()
    node = Sequence(line, column)
    while True:
        cur.pos += 1  # the dash
        cur.skip_spaces()
        if cur.at_line_end():
            cur.end_of_value()
            item = read_below(
                cur, indent, depth + 1, same_indent_sequence=False
            )
        else:
            item = read_node(cur, indent, depth + 1, allow_compact=True)
        node.append(item)
        nxt = cur.next_content_line()
        if nxt is None or cur.at_document_boundary() or nxt < indent:
            return node
        if nxt > indent:
            cur.error("bad indentation")
        if not _is_dash(cur):
            return node


def read_below(
    cur: Cursor, parent_indent: int, depth: int, same_indent_sequence: bool
):
    """The value of a key or dash that ends its line: the deeper block below it, or nothing."""
    line, column = cur.where()
    nxt = cur.next_content_line()
    if nxt is not None and not cur.at_document_boundary():
        if nxt > parent_indent:
            return read_node(cur, parent_indent, depth, allow_compact=True)
        if nxt == parent_indent and same_indent_sequence and _is_dash(cur):
            return read_sequence(cur, nxt, depth)
    return Scalar(line, column, "", "empty")


def read_node(cur: Cursor, parent_indent: int, depth: int, allow_compact: bool,
              same_indent_sequence: bool = False):
    """A node whose first character is at the cursor, or on a later line if it is a block that starts there.

    `allow_compact` is True where a mapping or sequence may begin on the same line (a dash item, or the document):
    `- a: 1` and `- - x`. It is False after a key, where `key: a: 1` is an error.
    """
    cur.skip_spaces()
    _skip_anchors(cur)
    if cur.at_line_end():
        cur.end_of_value()
        return read_below(cur, parent_indent, depth, same_indent_sequence)

    line, column = cur.where()
    indent_here = cur.indent()
    c = cur.char()
    if c == "*":
        return _read_alias(cur, line, column)
    if c in ("|", ">"):
        value, style = read_block_scalar(cur, parent_indent)
        return Scalar(line, column, value, style)
    if c in ("[", "{"):
        node = read_flow(cur, depth)
        cur.end_of_value()
        return node
    if c in ("'", '"'):
        return _read_quoted_node(
            cur, c, line, column, indent_here, depth, allow_compact
        )
    return _read_block_or_plain(
        cur, c, line, column, indent_here, depth, allow_compact
    )


def _skip_anchors(cur: Cursor) -> None:
    """Read the `&anchor` marks in front of a node; a tag (`!`) is not supported."""
    while cur.char() in ("&", "!"):
        if cur.char() == "!":
            cur.error("explicit tags are not supported")
        start = cur.pos
        cur.pos += 1
        name = read_name(cur)
        if not name:
            cur.error("an anchor needs a name", start)
        line, column = cur.where(start)
        cur.marks.add("anchor", line, column, name)
        cur.skip_spaces()


def _read_alias(cur: Cursor, line: int, column: int) -> Alias:
    start = cur.pos
    cur.pos += 1
    name = read_name(cur)
    if not name:
        cur.error("an alias needs a name", start)
    cur.marks.add("alias", line, column, name)
    cur.end_of_value()
    return Alias(line, column, name)


def _read_quoted_node(
    cur: Cursor,
    c: str,
    line: int,
    column: int,
    indent_here: int,
    depth: int,
    allow_compact: bool
):
    """A quoted scalar, or the mapping that starts with a quoted key."""
    quote_start = cur.pos
    value, style = read_quoted(cur, c)
    cur.skip_spaces()
    if cur.char() == ":":
        if not allow_compact:
            cur.error("a mapping cannot start on this line")
        cur.pos = quote_start
        return read_mapping(cur, indent_here, depth)
    cur.end_of_value()
    return Scalar(line, column, value, style)


def _read_block_or_plain(
    cur: Cursor,
    c: str,
    line: int,
    column: int,
    indent_here: int,
    depth: int,
    allow_compact: bool
):
    """A sequence, a mapping or a plain scalar."""
    if _is_dash(cur):
        if not allow_compact:
            cur.error("a sequence cannot start on this line")
        return read_sequence(cur, indent_here, depth)
    colon = _find_colon(cur)
    if colon is not None:
        if not allow_compact:
            cur.error("a mapping cannot start on this line", colon)
        return read_mapping(cur, indent_here, depth)
    if c in ",]}%@`":
        cur.error("this character cannot start a plain scalar")
    if c == "?" and cur.char(cur.pos + 1) in _BLANK_AFTER:
        cur.error("complex keys are not supported")
    value = read_plain_block(cur)
    cur.end_of_value()
    return Scalar(line, column, value, "plain")
