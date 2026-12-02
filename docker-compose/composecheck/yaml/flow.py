# python-kind: library
"""Flow collections, `[ ]` and `{ }`. They may run over several lines and may hold other flow collections (design 4.8).

A flow sequence holds values; a flow mapping holds `key: value` pairs, where a key may stand without a value. A pair
inside a sequence is not supported.
"""

from __future__ import annotations

from composecheck.yaml.cursor import Cursor
from composecheck.yaml.scalars import read_name, read_plain_flow, read_quoted
from composecheck.yaml.tree import Alias, Mapping, Scalar, Sequence


def read_flow(cur: Cursor, depth: int):
    start = cur.pos
    cur.enter(depth, start)
    line, column = cur.where()
    opener = cur.char()
    closer = "]" if opener == "[" else "}"
    node = Sequence(line, column) if opener == "[" else Mapping(line, column)
    cur.pos += 1
    while True:
        cur.skip_flow_space()
        if _at_closer(cur, opener, closer, start):
            return node
        if opener == "[":
            _sequence_item(cur, node, depth + 1)
        else:
            _mapping_entry(cur, node, depth + 1)
        cur.skip_flow_space()
        if cur.char() == ",":
            cur.pos += 1
            continue
        if _at_closer(cur, opener, closer, start):
            return node
        cur.error(f"expected ',' or '{closer}'")


def _at_closer(cur: Cursor, opener: str, closer: str, start: int) -> bool:
    """Whether the cursor is on the closer, which is then consumed; the end of the text is an error."""
    c = cur.char()
    if c == "":
        cur.error(f"the {opener} is never closed", start)
    if c == closer:
        cur.pos += 1
        return True
    return False


def _sequence_item(cur: Cursor, sequence: Sequence, depth: int) -> None:
    sequence.append(_flow_node(cur, depth))
    cur.skip_flow_space()
    if cur.char() == ":":
        cur.error("a pair inside a flow sequence is not supported")


def _mapping_entry(cur: Cursor, mapping: Mapping, depth: int) -> None:
    start = cur.pos
    line, column = cur.where()
    key_text, style = _flow_key_text(cur)
    if key_text in mapping:
        cur.error(f"duplicate key {key_text!r}", start)
    if style == "plain" and key_text == "<<":
        cur.marks.add("merge", line, column, "merge key")
    key = Scalar(line, column, key_text, style)
    cur.skip_flow_space()
    mapping.add(key, _flow_entry_value(cur, depth))


def _flow_key_text(cur: Cursor) -> tuple:
    """(the text of a key in a flow mapping, its style)."""
    c = cur.char()
    if c in ("&", "!", "*"):
        cur.error("anchors, aliases and tags cannot be used on a key")
    if c == "?":
        cur.error("complex keys are not supported")
    if c in ("'", '"'):
        return read_quoted(cur, c)
    if c == "" or c in ",]}":
        cur.error("expected a key")
    key_text = read_plain_flow(cur)
    if not key_text:
        cur.error("expected a key")
    return key_text, "plain"


def _flow_entry_value(cur: Cursor, depth: int):
    """The value after a key: the node after a `:`, or an empty scalar when there is no `:` or nothing after it."""
    if cur.char() == ":":
        cur.pos += 1
        cur.skip_flow_space()
        c = cur.char()
        if c == "" or c in ",}":
            return _empty_value(cur)
        return _flow_node(cur, depth)
    return _empty_value(cur)


def _empty_value(cur: Cursor) -> Scalar:
    line, column = cur.where()
    return Scalar(line, column, "", "empty")


def _skip_flow_anchors(cur: Cursor) -> None:
    """Read the `&anchor` marks in front of a value; a tag (`!`) is not supported."""
    while cur.char() in ("&", "!"):
        start = cur.pos
        if cur.char() == "!":
            cur.error("explicit tags are not supported")
        cur.pos += 1
        name = read_name(cur)
        if not name:
            cur.error("an anchor needs a name", start)
        line, column = cur.where(start)
        cur.marks.add("anchor", line, column, name)
        cur.skip_flow_space()


def _flow_alias(cur: Cursor, line: int, column: int) -> Alias:
    start = cur.pos
    cur.pos += 1
    name = read_name(cur)
    if not name:
        cur.error("an alias needs a name", start)
    cur.marks.add("alias", line, column, name)
    return Alias(line, column, name)


def _flow_node(cur: Cursor, depth: int):
    """One value in a flow collection, with any anchor in front of it."""
    _skip_flow_anchors(cur)
    line, column = cur.where()
    c = cur.char()
    if c in ("[", "{"):
        return read_flow(cur, depth)
    if c == "*":
        return _flow_alias(cur, line, column)
    if c in ("'", '"'):
        value, style = read_quoted(cur, c)
        return Scalar(line, column, value, style)
    if c == "" or c in ",]}":
        cur.error("expected a value")
    value = read_plain_flow(cur)
    if not value:
        cur.error("expected a value")
    return Scalar(line, column, value, "plain")
