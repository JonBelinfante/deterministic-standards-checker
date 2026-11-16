"""Flow collections, `[ ]` and `{ }`. They may run over several lines and may hold other flow collections (design 4.8).

A flow sequence holds values; a flow mapping holds `key: value` pairs, where a key may stand without a value. A pair
inside a sequence is not supported.
"""
from .cursor import Cursor
from .scalars import read_double, read_name, read_plain_flow, read_single
from .tree import Alias, Mapping, Scalar, Sequence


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
        c = cur.char()
        if c == "":
            cur.error(f"the {opener} is never closed", start)
        if c == closer:
            cur.pos += 1
            return node
        if opener == "[":
            _sequence_item(cur, node, depth + 1)
        else:
            _mapping_entry(cur, node, depth + 1)
        cur.skip_flow_space()
        c = cur.char()
        if c == ",":
            cur.pos += 1
            continue
        if c == closer:
            cur.pos += 1
            return node
        if c == "":
            cur.error(f"the {opener} is never closed", start)
        cur.error(f"expected ',' or '{closer}'")


def _sequence_item(cur: Cursor, sequence: Sequence, depth: int) -> None:
    sequence.append(_flow_node(cur, depth))
    cur.skip_flow_space()
    if cur.char() == ":":
        cur.error("a pair inside a flow sequence is not supported")


def _mapping_entry(cur: Cursor, mapping: Mapping, depth: int) -> None:
    start = cur.pos
    line, column = cur.where()
    c = cur.char()
    if c in ("&", "!", "*"):
        cur.error("anchors, aliases and tags cannot be used on a key")
    if c == "?":
        cur.error("complex keys are not supported")
    if c in ("'", '"'):
        key_text = read_single(cur) if c == "'" else read_double(cur)
        style = "single" if c == "'" else "double"
    elif c == "" or c in ",]}":
        cur.error("expected a key")
    else:
        key_text = read_plain_flow(cur)
        style = "plain"
        if not key_text:
            cur.error("expected a key")
    if key_text in mapping:
        cur.error(f"duplicate key {key_text!r}", start)
    if style == "plain" and key_text == "<<":
        cur.marks.add("merge", line, column, "merge key")
    key = Scalar(line, column, key_text, style)

    cur.skip_flow_space()
    if cur.char() == ":":
        cur.pos += 1
        cur.skip_flow_space()
        c = cur.char()
        if c == "" or c in ",}":
            value_line, value_column = cur.where()
            value = Scalar(value_line, value_column, "", "empty")
        else:
            value = _flow_node(cur, depth)
    else:
        value_line, value_column = cur.where()
        value = Scalar(value_line, value_column, "", "empty")
    mapping.add(key, value)


def _flow_node(cur: Cursor, depth: int):
    """One value in a flow collection, with any anchor in front of it."""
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
    line, column = cur.where()
    c = cur.char()
    if c in ("[", "{"):
        return read_flow(cur, depth)
    if c == "*":
        start = cur.pos
        cur.pos += 1
        name = read_name(cur)
        if not name:
            cur.error("an alias needs a name", start)
        cur.marks.add("alias", line, column, name)
        return Alias(line, column, name)
    if c in ("'", '"'):
        value = read_single(cur) if c == "'" else read_double(cur)
        return Scalar(line, column, value, "single" if c == "'" else "double")
    if c == "" or c in ",]}":
        cur.error("expected a value")
    value = read_plain_flow(cur)
    if not value:
        cur.error("expected a value")
    return Scalar(line, column, value, "plain")
