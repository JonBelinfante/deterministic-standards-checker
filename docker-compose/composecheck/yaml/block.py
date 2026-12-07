# python-kind: library
"""Block structure: mappings and sequences by indentation.

It also reads the nodes that hang from them (design 4.8). Each function
is entered with the cursor on the first character of its node. A
container reads its entries while the lines stay at its indentation, and
leaves the cursor on the first line it does not own (see
Cursor.next_content_line).
"""

from __future__ import annotations

__all__ = ["read_below", "read_key", "read_mapping", "read_node",
           "read_sequence"]

from typing import NamedTuple

from composecheck.yaml.cursor import at_document_boundary, Cursor
from composecheck.yaml.flow import read_flow
from composecheck.yaml.scalars import (
    read_block_scalar,
    read_name,
    read_plain_block,
    read_quoted,
)
from composecheck.yaml.tree import Alias, Mapping, Node, Scalar, Sequence

_BLANK_AFTER = ("", " ", "\t", "\n")
NEWLINE = "\n"
BLANKS = " \t"
COMMENT = "#"
COLON = ":"
DASH = "-"
QUOTES = ("'", '"')
TAG = "!"
ANCHOR_OR_TAG = ("&", TAG)
PLAIN = "plain"
NO_COLON = "expected ':' after the key"
NO_ENTRY_NAME = "expected a key"
NO_COMPLEX_ENTRY = "complex keys are not supported"
BAD_INDENTATION = "bad indentation"


class _Place(NamedTuple):
    # Where a node begins, and whether a collection may begin there.
    line: int
    column: int
    indent: int
    depth: int
    compact: bool


def _is_dash(cur: Cursor) -> bool:
    # A dash that starts a sequence item.
    return cur.char() == DASH and cur.char(cur.pos + 1) in _BLANK_AFTER


def _find_colon(cur: Cursor) -> int | None:
    # The position of a `: ` (or a colon at the end of the line) on
    # this line, before any comment.
    start = cur.pos
    index = start
    while index < cur.size and cur.text[index] != NEWLINE:
        if _starts_comment(cur.text, index, start):
            return None
        if _is_colon_here(cur, index):
            return index
        index += 1
    return None


def _starts_comment(text: str, index: int, start: int) -> bool:
    # A `#` after a blank starts a comment.
    return text[index] == COMMENT and index > start and (
        text[index - 1] in BLANKS
    )


def _is_colon_here(cur: Cursor, index: int) -> bool:
    # A `:` followed by a blank or the end of the line.
    return cur.text[index] == COLON and cur.char(index + 1) in _BLANK_AFTER


def read_key(cur: Cursor) -> Scalar:
    """Read a mapping key, leaving the cursor on the colon after it.

    Args:
        cur: The cursor.

    Returns:
        The key.
    """
    start = cur.pos
    line, column = cur.where()
    char = cur.char()
    _reject_key_start(cur, char, start)
    if char in QUOTES:
        value, style = read_quoted(cur, char)
        cur.skip_spaces()
        if cur.char() != COLON:
            cur.error(NO_COLON)
        return Scalar(line, column, value, style)
    end = _plain_key_end(cur, start)
    if cur.char(end) != COLON:
        cur.error(NO_COLON, end)
    value = cur.text[start:end].rstrip(BLANKS)
    if not value:
        cur.error(NO_ENTRY_NAME)
    cur.pos = end
    return Scalar(line, column, value, PLAIN)


def _reject_key_start(cur: Cursor, char: str, start: int) -> None:
    # A key cannot be a complex key, an anchor, alias or tag, a dash, or
    # start with a flow or special character.
    if char == "?" and cur.char(start + 1) in _BLANK_AFTER:
        cur.error(NO_COMPLEX_ENTRY)
    if char in ("&", "*", TAG):
        cur.error("anchors, aliases and tags cannot be used on a key")
    if _is_dash(cur) or char in ",]}[{%@`|>":
        cur.error(NO_ENTRY_NAME)


def _plain_key_end(cur: Cursor, start: int) -> int:
    # Where a plain key ends: at its `:` followed by a blank, at a ` #`
    # comment, or at the end of the line.
    end = start
    while end < cur.size and cur.text[end] != NEWLINE:
        if _is_colon_here(cur, end) or _starts_comment(cur.text, end, start):
            break
        end += 1
    return end


def _read_entry(cur: Cursor, node: Mapping, indent: int, depth: int) -> None:
    # One `key: value` of a block mapping.
    key_start = cur.pos
    key = read_key(cur)
    if key.value in node:
        cur.error(f"duplicate key {key.value!r}", key_start)
    if key.style == PLAIN and key.value == "<<":
        cur.marks.add("merge", key.line, key.column, "merge key")
    # Step over the colon.
    cur.pos += 1
    value = read_node(
        cur, indent, depth + 1, allow_compact=False, same_indent_sequence=True
    )
    node.add(key, value)


def _same_block(cur: Cursor, indent: int) -> bool:
    # Move to the next content line; True when it is at the indentation
    # of the block, False when the block has ended.
    following = cur.next_content_line()
    if following is None or at_document_boundary(cur) or following < indent:
        return False
    if following > indent:
        cur.error(BAD_INDENTATION)
    return True


def read_mapping(cur: Cursor, indent: int, depth: int) -> Mapping:
    """Read a block mapping.

    Args:
        cur: The cursor, on the first key.
        indent: The indentation of its keys.
        depth: Its nesting level.

    Returns:
        The mapping.
    """
    cur.enter(depth)
    line, column = cur.where()
    node = Mapping(line, column)
    more = True
    while more:
        _read_entry(cur, node, indent, depth)
        more = _same_block(cur, indent)
    return node


def read_sequence(cur: Cursor, indent: int, depth: int) -> Sequence:
    """Read a block sequence.

    Args:
        cur: The cursor, on the first dash.
        indent: The indentation of its dashes.
        depth: Its nesting level.

    Returns:
        The sequence.
    """
    cur.enter(depth)
    line, column = cur.where()
    node = Sequence(line, column)
    more = True
    while more:
        node.append(_read_item(cur, indent, depth))
        more = _same_block(cur, indent) and _is_dash(cur)
    return node


def _read_item(cur: Cursor, indent: int, depth: int) -> Node:
    # The item after the dash at the cursor.
    cur.pos += 1
    cur.skip_spaces()
    if cur.at_line_end():
        cur.end_of_value()
        return read_below(cur, indent, depth + 1, same_indent_sequence=False)
    return read_node(cur, indent, depth + 1, allow_compact=True)


def read_below(
    cur: Cursor,
    parent_indent: int,
    depth: int,
    *,
    same_indent_sequence: bool,
) -> Node:
    """Read the value of a key or dash that ends its line.

    Args:
        cur: The cursor.
        parent_indent: The indentation of the key or dash.
        depth: The nesting level of the value.
        same_indent_sequence: Whether a sequence at the same indentation
            belongs to the key.

    Returns:
        The deeper block below, or an empty scalar.
    """
    line, column = cur.where()
    following = cur.next_content_line()
    if following is not None and not at_document_boundary(cur):
        if following > parent_indent:
            return read_node(cur, parent_indent, depth, allow_compact=True)
        level = following == parent_indent and same_indent_sequence
        if level and _is_dash(cur):
            return read_sequence(cur, following, depth)
    return Scalar(line, column, "", "empty")


def read_node(
    cur: Cursor,
    parent_indent: int,
    depth: int,
    *,
    allow_compact: bool,
    same_indent_sequence: bool = False,
) -> Node:
    """Read a node at the cursor, or a block that starts below it.

    `allow_compact` is True where a mapping or sequence may begin on the
    same line (a dash item, or the document): `- a: 1` and `- - x`. It
    is False after a key, where `key: a: 1` is an error.

    Args:
        cur: The cursor.
        parent_indent: The indentation of the containing node.
        depth: The nesting level of the node.
        allow_compact: Whether a collection may begin on this line.
        same_indent_sequence: Whether a sequence at the same indentation
            belongs to the key.

    Returns:
        The node.
    """
    cur.skip_spaces()
    _skip_anchors(cur)
    if cur.at_line_end():
        cur.end_of_value()
        return read_below(
            cur,
            parent_indent,
            depth,
            same_indent_sequence=same_indent_sequence,
        )
    line, column = cur.where()
    place = _Place(line, column, cur.indent(), depth, allow_compact)
    return _read_here(cur, parent_indent, place)


def _read_here(cur: Cursor, parent_indent: int, place: _Place) -> Node:
    # The node that starts at the cursor.
    char = cur.char()
    if char == "*":
        return _read_alias(cur, place.line, place.column)
    if char in ("|", ">"):
        value, style = read_block_scalar(cur, parent_indent)
        return Scalar(place.line, place.column, value, style)
    if char in ("[", "{"):
        return _read_flow_node(cur, place.depth)
    reader = _read_quoted_node if char in QUOTES else _read_block_or_plain
    return reader(cur, char, place)


def _read_flow_node(cur: Cursor, depth: int) -> Node:
    # A flow collection that is the whole value.
    node = read_flow(cur, depth)
    cur.end_of_value()
    return node


def _skip_anchors(cur: Cursor) -> None:
    # Read the `&anchor` marks in front of a node; a tag is not
    # supported.
    while cur.char() in ANCHOR_OR_TAG:
        if cur.char() == TAG:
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
    # An alias that is the whole value.
    start = cur.pos
    cur.pos += 1
    name = read_name(cur)
    if not name:
        cur.error("an alias needs a name", start)
    cur.marks.add("alias", line, column, name)
    cur.end_of_value()
    return Alias(line, column, name)


def _read_quoted_node(cur: Cursor, quote: str, place: _Place) -> Node:
    # A quoted scalar, or the mapping that starts with a quoted key.
    quote_start = cur.pos
    value, style = read_quoted(cur, quote)
    cur.skip_spaces()
    if cur.char() == COLON:
        if not place.compact:
            cur.error("a mapping cannot start on this line")
        cur.pos = quote_start
        return read_mapping(cur, place.indent, place.depth)
    cur.end_of_value()
    return Scalar(place.line, place.column, value, style)


def _read_block_or_plain(cur: Cursor, char: str, place: _Place) -> Node:
    # A sequence, a mapping or a plain scalar.
    if _is_dash(cur):
        if not place.compact:
            cur.error("a sequence cannot start on this line")
        return read_sequence(cur, place.indent, place.depth)
    colon = _find_colon(cur)
    if colon is not None:
        if not place.compact:
            cur.error("a mapping cannot start on this line", colon)
        return read_mapping(cur, place.indent, place.depth)
    return _read_plain(cur, char, place)


def _read_plain(cur: Cursor, char: str, place: _Place) -> Scalar:
    # A plain scalar that is the whole value.
    if char in ",]}%@`":
        cur.error("this character cannot start a plain scalar")
    if char == "?" and cur.char(cur.pos + 1) in _BLANK_AFTER:
        cur.error(NO_COMPLEX_ENTRY)
    value = read_plain_block(cur)
    cur.end_of_value()
    return Scalar(place.line, place.column, value, PLAIN)
