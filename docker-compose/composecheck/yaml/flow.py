# python-kind: library
"""Flow collections, `[ ]` and `{ }` (design 4.8).

They may run over several lines and may hold other flow collections. A
flow sequence holds values; a flow mapping holds `key: value` pairs,
where a key may stand without a value. A pair inside a sequence is not
supported.
"""

from __future__ import annotations

__all__ = ["read_flow"]

from composecheck.yaml.cursor import Cursor
from composecheck.yaml.scalars import read_name, read_plain_flow, read_quoted
from composecheck.yaml.tree import Alias, Mapping, Node, Scalar, Sequence

OPEN_SEQUENCE = "["
OPENERS = ("[", "{")
QUOTES = ("'", '"')
ANCHOR_OR_TAG = ("&", "!")
TAG = "!"
COLON = ":"
PLAIN = "plain"
NO_ENTRY_NAME = "expected a key"
NO_VALUE = "expected a value"


def read_flow(cur: Cursor, depth: int) -> Node:
    """Read a flow collection.

    Args:
        cur: The cursor, on the opening bracket.
        depth: The nesting level of the collection.

    Returns:
        A sequence or a mapping.
    """
    start = cur.pos
    cur.enter(depth, start)
    line, column = cur.where()
    opener = cur.char()
    sequence = opener == OPEN_SEQUENCE
    closer = "]" if sequence else "}"
    node = Sequence(line, column) if sequence else Mapping(line, column)
    cur.pos += 1
    cur.skip_flow_space()
    done = _at_closer(cur, opener, closer, start)
    while not done:
        if isinstance(node, Sequence):
            _sequence_item(cur, node, depth + 1)
        else:
            _mapping_entry(cur, node, depth + 1)
        done = _after_item(cur, opener, closer, start)
    return node


def _after_item(cur: Cursor, opener: str, closer: str, start: int) -> bool:
    # Read the comma or closer after an item; True when the collection
    # is closed.
    cur.skip_flow_space()
    if cur.char() == ",":
        cur.pos += 1
        cur.skip_flow_space()
        return _at_closer(cur, opener, closer, start)
    if _at_closer(cur, opener, closer, start):
        return True
    cur.error(f"expected ',' or '{closer}'")


def _at_closer(cur: Cursor, opener: str, closer: str, start: int) -> bool:
    # Whether the cursor is on the closer, which is then consumed; the
    # end of the text is an error.
    char = cur.char()
    if not char:
        cur.error(f"the {opener} is never closed", start)
    if char == closer:
        cur.pos += 1
        return True
    return False


def _sequence_item(cur: Cursor, sequence: Sequence, depth: int) -> None:
    # One item of a flow sequence.
    sequence.append(_flow_node(cur, depth))
    cur.skip_flow_space()
    if cur.char() == COLON:
        cur.error("a pair inside a flow sequence is not supported")


def _mapping_entry(cur: Cursor, mapping: Mapping, depth: int) -> None:
    # One pair of a flow mapping.
    start = cur.pos
    line, column = cur.where()
    key_text, style = _flow_key_text(cur)
    if key_text in mapping:
        cur.error(f"duplicate key {key_text!r}", start)
    if style == PLAIN and key_text == "<<":
        cur.marks.add("merge", line, column, "merge key")
    key = Scalar(line, column, key_text, style)
    cur.skip_flow_space()
    mapping.add(key, _flow_entry_value(cur, depth))


def _flow_key_text(cur: Cursor) -> tuple[str, str]:
    # The text of a key in a flow mapping, and its style.
    char = cur.char()
    if char in ("&", TAG, "*"):
        cur.error("anchors, aliases and tags cannot be used on a key")
    if char == "?":
        cur.error("complex keys are not supported")
    if char in QUOTES:
        return read_quoted(cur, char)
    if not char or char in ",]}":
        cur.error(NO_ENTRY_NAME)
    key_text = read_plain_flow(cur)
    if not key_text:
        cur.error(NO_ENTRY_NAME)
    return key_text, PLAIN


def _flow_entry_value(cur: Cursor, depth: int) -> Node:
    # The value after a key: the node after a `:`, or an empty scalar
    # when there is no `:` or nothing after it.
    if cur.char() != COLON:
        return _empty_value(cur)
    cur.pos += 1
    cur.skip_flow_space()
    char = cur.char()
    if not char or char in ",}":
        return _empty_value(cur)
    return _flow_node(cur, depth)


def _empty_value(cur: Cursor) -> Scalar:
    # The scalar that stands where no value is written.
    line, column = cur.where()
    return Scalar(line, column, "", "empty")


def _skip_flow_anchors(cur: Cursor) -> None:
    # Read the `&anchor` marks in front of a value; a tag is not
    # supported.
    while cur.char() in ANCHOR_OR_TAG:
        start = cur.pos
        if cur.char() == TAG:
            cur.error("explicit tags are not supported")
        cur.pos += 1
        name = read_name(cur)
        if not name:
            cur.error("an anchor needs a name", start)
        line, column = cur.where(start)
        cur.marks.add("anchor", line, column, name)
        cur.skip_flow_space()


def _flow_alias(cur: Cursor, line: int, column: int) -> Alias:
    # An alias in a flow collection.
    start = cur.pos
    cur.pos += 1
    name = read_name(cur)
    if not name:
        cur.error("an alias needs a name", start)
    cur.marks.add("alias", line, column, name)
    return Alias(line, column, name)


def _flow_node(cur: Cursor, depth: int) -> Node:
    # One value in a flow collection, with any anchor in front of it.
    _skip_flow_anchors(cur)
    line, column = cur.where()
    char = cur.char()
    if char in OPENERS:
        return read_flow(cur, depth)
    if char == "*":
        return _flow_alias(cur, line, column)
    return _flow_scalar(cur, line, column)


def _flow_scalar(cur: Cursor, line: int, column: int) -> Scalar:
    # A quoted or plain scalar in a flow collection.
    char = cur.char()
    if char in QUOTES:
        value, style = read_quoted(cur, char)
        return Scalar(line, column, value, style)
    if not char or char in ",]}":
        cur.error(NO_VALUE)
    value = read_plain_flow(cur)
    if not value:
        cur.error(NO_VALUE)
    return Scalar(line, column, value, PLAIN)
