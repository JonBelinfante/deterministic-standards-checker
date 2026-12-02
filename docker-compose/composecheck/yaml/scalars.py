# python-kind: library
"""Scalars: plain, single-quoted, double-quoted, and block (literal `|` and folded `>`).

Each function reads from the cursor and leaves it at the end of what it read. Quoted scalars must close on the line
they open on; a block scalar is read in full here.
"""

from __future__ import annotations

from composecheck.yaml.cursor import Cursor

HEX_DIGITS = "0123456789abcdefABCDEF"
HEX_LENGTH = {"x": 2, "u": 4, "U": 8}
ESCAPES = {
    "0": "\0",
    "a": "\a",
    "b": "\b",
    "t": "\t",
    "\t": "\t",
    "n": "\n",
    "v": "\v",
    "f": "\f",
    "r": "\r",
    "e": "\x1b",
    " ": " ",
    '"': '"',
    "/": "/",
    "\\": "\\",
    "N": "\x85",
    "_": "\xa0",
    "L": " ",
    "P": " ",
}
FLOW_STOP = ",[]{}"
NAME_STOP = " \t\n" + FLOW_STOP


def read_name(cur: Cursor) -> str:
    """An anchor or alias name: the characters up to a space, a line end or a flow indicator."""
    start = cur.pos
    i = start
    while i < cur.size and cur.text[i] not in NAME_STOP:
        i += 1
    cur.pos = i
    return cur.text[start:i]


def read_single(cur: Cursor) -> str:
    start = cur.pos
    text = cur.text
    i = start + 1
    out = []
    while True:
        if i >= cur.size or text[i] == "\n":
            cur.error("unclosed quotation mark", start)
        c = text[i]
        if c == "'":
            if i + 1 < cur.size and text[i + 1] == "'":
                out.append("'")
                i += 2
                continue
            cur.pos = i + 1
            return "".join(out)
        out.append(c)
        i += 1


def read_double(cur: Cursor) -> str:
    start = cur.pos
    text = cur.text
    i = start + 1
    out = []
    while True:
        if i >= cur.size or text[i] == "\n":
            cur.error("unclosed quotation mark", start)
        c = text[i]
        if c == '"':
            cur.pos = i + 1
            return "".join(out)
        if c != "\\":
            out.append(c)
            i += 1
            continue
        piece, i = _escape(cur, i, start)
        out.append(piece)


def _escape(cur: Cursor, i: int, start: int) -> tuple[str, int]:
    """The escape that starts with the backslash at `i`: (its character, the index after it)."""
    n = cur.text[i + 1] if i + 1 < cur.size else ""
    if n in ("", "\n"):
        # a line break inside quotes is not supported
        cur.error("unclosed quotation mark", start)
    if n in HEX_LENGTH:
        return _hex_escape(cur, i, n)
    if n in ESCAPES:
        return ESCAPES[n], i + 2
    return cur.error("unknown escape in a double-quoted text", i)


def _hex_escape(cur: Cursor, i: int, n: str) -> tuple[str, int]:
    """`\\xNN`, `\\uNNNN` or `\\UNNNNNNNN`."""
    digits = cur.text[i + 2:i + 2 + HEX_LENGTH[n]]
    if len(digits) != HEX_LENGTH[n] or any(
        d not in HEX_DIGITS for d in digits
    ):
        cur.error("invalid escape in a double-quoted text", i)
    code = int(digits, 16)
    if code > 0x10FFFF or 0xD800 <= code <= 0xDFFF:
        cur.error("invalid escape in a double-quoted text", i)
    return chr(code), i + 2 + HEX_LENGTH[n]


def read_quoted(cur: Cursor, quote: str) -> tuple[str, str]:
    """A quoted scalar that starts with `quote`: (its text, `single` or `double`)."""
    return (
        read_single(cur), "single"
    ) if quote == "'" else (read_double(cur), "double")


def read_plain_block(cur: Cursor) -> str:
    """A plain scalar in block context: to the end of the line, or a comment."""
    text = cur.text
    start = cur.pos
    i = start
    while i < cur.size and text[i] != "\n":
        if text[i] == "#" and i > start and text[i - 1] in " \t":
            break
        i += 1
    value = text[start:i].rstrip(" \t")
    cur.pos = start + len(value)
    return value


def read_plain_flow(cur: Cursor) -> str:
    """A plain scalar in flow context. It may run over lines: the words are joined with one space."""
    text = cur.text
    parts = []
    while True:
        start = cur.pos
        i = _plain_flow_end(cur, start)
        piece = text[start:i].rstrip(" \t")
        if piece:
            parts.append(piece)
        cur.pos = i
        if i < cur.size and text[i] == "\n":
            cur.skip_flow_space()
            c = cur.char()
            if parts and c and c not in ",[]{}:":
                continue
        return " ".join(parts)


def _plain_flow_end(cur: Cursor, start: int) -> int:
    """Where a plain scalar in flow context ends on this line."""
    i = start
    while i < cur.size:
        if _plain_flow_stops(cur, i, start):
            break
        i += 1
    return i


def _plain_flow_stops(cur: Cursor, i: int, start: int) -> bool:
    """A newline, a flow indicator, a `:` followed by a blank or an indicator, or a ` #` comment."""
    text = cur.text
    c = text[i]
    if c in "\n" + FLOW_STOP:
        return True
    if c == ":":
        return i + 1 >= cur.size or text[i + 1] in " \t\n" + FLOW_STOP
    return c == "#" and i > start and text[i - 1] in " \t"


def read_block_scalar(cur: Cursor, parent_indent: int) -> tuple[str, str]:
    """A literal (`|`) or folded (`>`) scalar. The cursor is on the indicator. Returns the value and the style.

    The content indentation is the first content line's, or the parent's plus an explicit indicator. Chomping: clip
    (default), strip (`-`) or keep (`+`).
    """
    style = "literal" if cur.char() == "|" else "folded"
    chomp, explicit = _read_indicators(cur)
    cur.end_of_value()
    content_indent = max(
        parent_indent, 0
    ) + explicit if explicit is not None else None
    # the content lines, with None for a blank line
    lines = _content_lines(cur, parent_indent, content_indent)
    trailing = 0
    while lines and lines[-1] is None:
        lines.pop()
        trailing += 1
    if style == "literal":
        body = "\n".join("" if line is None else line for line in lines)
    else:
        body = _fold(lines)
    return _chomped(body, lines, trailing, chomp), style


def _read_indicators(cur: Cursor) -> tuple[str, int | None]:
    """The chomping and indentation indicators after `|` or `>`, in either order; leaves the cursor after them."""
    text = cur.text
    i = cur.pos + 1
    chomp = None
    explicit = None
    while i < cur.size and text[i] in "+-0123456789":
        chomp, explicit = _indicator(cur, i, text[i], chomp, explicit)
        i += 1
    cur.pos = i
    return chomp or "clip", explicit


def _indicator(
    cur: Cursor, i: int, c: str, chomp: str | None, explicit: int | None
) -> tuple[str | None, int | None]:
    """One indicator character: a chomping one (`-` strip, `+` keep) or an indentation digit; each may appear once."""
    if c in "+-":
        if chomp is not None:
            cur.error("a block scalar has two chomping indicators", i)
        return ("strip" if c == "-" else "keep"), explicit
    if explicit is not None or c == "0":
        cur.error("a block scalar has an invalid indentation indicator", i)
    return chomp, int(c)


def _content_lines(
    cur: Cursor, parent_indent: int, content_indent: int | None
) -> list:
    """The lines of a block scalar's content, with None for a blank line; leaves the cursor at the end of the last one."""
    text = cur.text
    lines = []
    p = cur.after_line(cur.pos)
    while p < cur.size:
        e = cur.eol(p)
        line = text[p:e]
        if line.strip(" \t") == "":
            lines.append(None)
            p = e + 1
            continue
        indent = len(line) - len(line.lstrip(" "))
        if content_indent is None:
            if indent <= parent_indent:
                break
            content_indent = indent
        if indent < content_indent:
            break
        lines.append(line[content_indent:])
        p = e + 1
    if p - 1 >= cur.pos:
        cur.pos = min(p - 1, cur.size)
    return lines


def _chomped(body: str, lines: list, trailing: int, chomp: str) -> str:
    """The value of a block scalar after chomping: clip (one final newline), strip (none) or keep (all of them)."""
    if not lines:
        return "\n" * trailing if chomp == "keep" else ""
    if chomp == "strip":
        return body
    if chomp == "keep":
        return body + "\n" * (1 + trailing)
    return body + "\n"


def _fold(lines) -> str:
    """Folded text: a line break between two lines becomes a space; each blank line becomes a line break."""
    out = []
    newlines = 0
    have_content = False
    for line in lines:
        if line is None:
            newlines += 1
            continue
        if have_content:
            out.append("\n" * newlines if newlines else " ")
        else:
            out.append("\n" * newlines)
        out.append(line)
        have_content = True
        newlines = 0
    return "".join(out)
