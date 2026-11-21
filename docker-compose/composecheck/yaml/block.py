"""Block structure: mappings and sequences by indentation, and the nodes that hang from them (design 4.8).

Each function is entered with the cursor on the first character of its node. A container reads its entries while
the lines stay at its indentation, and leaves the cursor on the first line it does not own (see Cursor.next_content_line).
"""
from typing import Optional

from .cursor import Cursor
from .flow import read_flow
from .scalars import read_block_scalar, read_double, read_name, read_plain_block, read_single
from .tree import Alias, Mapping, Scalar, Sequence

_BLANK_AFTER = ("", " ", "\t", "\n")


def _is_dash(cur: Cursor) -> bool:
    return cur.char() == "-" and cur.char(cur.pos + 1) in _BLANK_AFTER


def _find_colon(cur: Cursor) -> Optional[int]:
    """The position of a `: ` (or a colon at the end of the line) on this line, before any comment."""
    text = cur.text
    start = cur.pos
    i = start
    while i < cur.size and text[i] != "\n":
        c = text[i]
        if c == "#" and i > start and text[i - 1] in " \t":
            return None
        if c == ":" and (i + 1 >= cur.size or text[i + 1] in " \t\n"):
            return i
        i += 1
    return None


def read_key(cur: Cursor) -> Scalar:
    """A mapping key. Leaves the cursor on the colon after it."""
    start = cur.pos
    line, column = cur.where()
    c = cur.char()
    if c == "?" and cur.char(start + 1) in _BLANK_AFTER:
        cur.error("complex keys are not supported")
    if c in ("&", "*", "!"):
        cur.error("anchors, aliases and tags cannot be used on a key")
    if _is_dash(cur) or c in ",]}[{%@`|>":
        cur.error("expected a key")
    if c in ("'", '"'):
        value = read_single(cur) if c == "'" else read_double(cur)
        style = "single" if c == "'" else "double"
        cur.skip_spaces()
        if cur.char() != ":":
            cur.error("expected ':' after the key")
        return Scalar(line, column, value, style)
    i = start
    text = cur.text
    while i < cur.size and text[i] != "\n":
        if text[i] == ":" and cur.char(i + 1) in _BLANK_AFTER:
            break
        if text[i] == "#" and i > start and text[i - 1] in " \t":
            break
        i += 1
    if cur.char(i) != ":":
        cur.error("expected ':' after the key", i)
    value = text[start:i].rstrip(" \t")
    if not value:
        cur.error("expected a key")
    cur.pos = i
    return Scalar(line, column, value, "plain")


def read_mapping(cur: Cursor, indent: int, depth: int) -> Mapping:
    cur.enter(depth)
    line, column = cur.where()
    node = Mapping(line, column)
    while True:
        key_start = cur.pos
        key = read_key(cur)
        if key.value in node:
            cur.error(f"duplicate key {key.value!r}", key_start)
        if key.style == "plain" and key.value == "<<":
            cur.marks.add("merge", key.line, key.column, "merge key")
        cur.pos += 1  # the colon
        value = read_node(cur, indent, depth + 1, allow_compact=False, same_indent_sequence=True)
        node.add(key, value)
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
            item = read_below(cur, indent, depth + 1, same_indent_sequence=False)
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


def read_below(cur: Cursor, parent_indent: int, depth: int, same_indent_sequence: bool):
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
    if cur.at_line_end():
        cur.end_of_value()
        return read_below(cur, parent_indent, depth, same_indent_sequence)

    line, column = cur.where()
    indent_here = cur.indent()
    c = cur.char()
    if c == "*":
        start = cur.pos
        cur.pos += 1
        name = read_name(cur)
        if not name:
            cur.error("an alias needs a name", start)
        cur.marks.add("alias", line, column, name)
        cur.end_of_value()
        return Alias(line, column, name)
    if c in ("|", ">"):
        value, style = read_block_scalar(cur, parent_indent)
        return Scalar(line, column, value, style)
    if c in ("[", "{"):
        node = read_flow(cur, depth)
        cur.end_of_value()
        return node
    if c in ("'", '"'):
        quote_start = cur.pos
        value = read_single(cur) if c == "'" else read_double(cur)
        style = "single" if c == "'" else "double"
        cur.skip_spaces()
        if cur.char() == ":":
            if not allow_compact:
                cur.error("a mapping cannot start on this line")
            cur.pos = quote_start
            return read_mapping(cur, indent_here, depth)
        cur.end_of_value()
        return Scalar(line, column, value, style)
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
