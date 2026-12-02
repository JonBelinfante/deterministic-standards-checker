# python-kind: library
"""Scalars: plain, quoted and block.

Block scalars are literal (`|`) or folded (`>`). Each function reads
from the cursor and leaves it at the end of what it read. Quoted scalars
must close on the line they open on; a block scalar is read in full
here.
"""

from __future__ import annotations

__all__ = [
    "read_block_scalar",
    "read_double",
    "read_name",
    "read_plain_block",
    "read_plain_flow",
    "read_quoted",
    "read_single",
]

from composecheck.yaml.cursor import Cursor

HEX_DIGITS = "0123456789abcdefABCDEF"
HEX_LENGTH = {"x": 2, "u": 4, "U": 8}
TAB = "\t"
SPACE = " "
DOUBLE = '"'
BACKSLASH = "\\"
HEX_BASE = 16
LAST_CODE_POINT = 0x10FFFF
SURROGATES = range(0xD800, 0xE000)
ESCAPES = {
    "0": "\0",
    "a": "\a",
    "b": "\b",
    "t": TAB,
    TAB: TAB,
    "n": "\n",
    "v": "\v",
    "f": "\f",
    "r": "\r",
    "e": "\x1b",
    SPACE: SPACE,
    DOUBLE: DOUBLE,
    "/": "/",
    BACKSLASH: BACKSLASH,
    "N": "\x85",
    "_": "\xa0",
    "L": " ",
    "P": " ",
}
NEWLINE = "\n"
BLANKS = " \t"
BLANKS_AND_END = " \t\n"
COMMENT = "#"
SINGLE = "'"
FLOW_STOP = ",[]{}"
NAME_STOP = BLANKS_AND_END + FLOW_STOP
INDICATORS = "+-0123456789"
CLIP = "clip"
KEEP = "keep"
STRIP = "strip"
LITERAL = "literal"
UNCLOSED = "unclosed quotation mark"
BAD_ESCAPE = "invalid escape in a double-quoted text"


def read_name(cur: Cursor) -> str:
    """Read the name of an anchor or alias.

    It runs to a space, a line end or a flow indicator.

    Args:
        cur: The cursor.

    Returns:
        The name.
    """
    start = cur.pos
    end = start
    while end < cur.size and cur.text[end] not in NAME_STOP:
        end += 1
    cur.pos = end
    return cur.text[start:end]


def read_single(cur: Cursor) -> str:
    """Read a single-quoted scalar.

    Args:
        cur: The cursor, on the opening mark.

    Returns:
        The text.
    """
    start = cur.pos
    text = cur.text
    index = start + 1
    out = []
    while index < cur.size and text[index] != NEWLINE:
        if text[index] != SINGLE:
            out.append(text[index])
            index += 1
        elif index + 1 < cur.size and text[index + 1] == SINGLE:
            out.append(SINGLE)
            index += 2
        else:
            cur.pos = index + 1
            return "".join(out)
    cur.error(UNCLOSED, start)


def read_double(cur: Cursor) -> str:
    """Read a double-quoted scalar.

    Args:
        cur: The cursor, on the opening mark.

    Returns:
        The text, with its escapes read.
    """
    start = cur.pos
    text = cur.text
    index = start + 1
    out = []
    while index < cur.size and text[index] != NEWLINE:
        if text[index] == DOUBLE:
            cur.pos = index + 1
            return "".join(out)
        if text[index] == BACKSLASH:
            piece, index = _escape(cur, index, start)
        else:
            piece, index = text[index], index + 1
        out.append(piece)
    cur.error(UNCLOSED, start)


def _escape(cur: Cursor, index: int, start: int) -> tuple[str, int]:
    # The escape that starts with the backslash at `index`: its
    # character, and the index after it.
    letter = cur.text[index + 1] if index + 1 < cur.size else ""
    if letter in ("", NEWLINE):
        # A line break inside quotes is not supported.
        cur.error(UNCLOSED, start)
    if letter in HEX_LENGTH:
        return _hex_escape(cur, index, letter)
    if letter not in ESCAPES:
        cur.error("unknown escape in a double-quoted text", index)
    return ESCAPES[letter], index + 2


def _hex_escape(cur: Cursor, index: int, letter: str) -> tuple[str, int]:
    # A `\x`, `\u` or `\U` escape.
    length = HEX_LENGTH[letter]
    digits = cur.text[index + 2:index + 2 + length]
    if len(digits) != length or any(
        digit not in HEX_DIGITS for digit in digits
    ):
        cur.error(BAD_ESCAPE, index)
    code = int(digits, HEX_BASE)
    if code > LAST_CODE_POINT or code in SURROGATES:
        cur.error(BAD_ESCAPE, index)
    return chr(code), index + 2 + length


def read_quoted(cur: Cursor, quote: str) -> tuple[str, str]:
    """Read a quoted scalar.

    Args:
        cur: The cursor, on the opening mark.
        quote: The mark.

    Returns:
        The text, and the style, `single` or `double`.
    """
    if quote == SINGLE:
        return read_single(cur), "single"
    return read_double(cur), "double"


def read_plain_block(cur: Cursor) -> str:
    """Read a plain scalar in block context.

    It runs to the end of the line, or a comment.

    Args:
        cur: The cursor.

    Returns:
        The text.
    """
    text = cur.text
    start = cur.pos
    end = start
    while end < cur.size and text[end] != NEWLINE:
        if text[end] == COMMENT and end > start and text[end - 1] in BLANKS:
            break
        end += 1
    value = text[start:end].rstrip(BLANKS)
    cur.pos = start + len(value)
    return value


def read_plain_flow(cur: Cursor) -> str:
    """Read a plain scalar in flow context.

    It may run over lines: the words are joined with one space.

    Args:
        cur: The cursor.

    Returns:
        The text.
    """
    parts: list[str] = []
    more = True
    while more:
        start = cur.pos
        end = _plain_flow_end(cur, start)
        piece = cur.text[start:end].rstrip(BLANKS)
        if piece:
            parts.append(piece)
        cur.pos = end
        more = _continues_below(cur, started=bool(parts))
    return SPACE.join(parts)


def _continues_below(cur: Cursor, *, started: bool) -> bool:
    # Whether a flow scalar goes on after the line break at the cursor,
    # which is then skipped.
    if cur.char() != NEWLINE:
        return False
    cur.skip_flow_space()
    char = cur.char()
    return started and bool(char) and char not in FLOW_STOP + ":"


def _plain_flow_end(cur: Cursor, start: int) -> int:
    # Where a plain scalar in flow context ends on this line.
    end = start
    while end < cur.size and not _plain_flow_stops(cur, end, start):
        end += 1
    return end


def _plain_flow_stops(cur: Cursor, index: int, start: int) -> bool:
    # A newline, a flow indicator, a `:` followed by a blank or an
    # indicator, or a ` #` comment.
    text = cur.text
    char = text[index]
    if char in NEWLINE + FLOW_STOP:
        return True
    if char == ":":
        return index + 1 >= cur.size or text[index + 1] in NAME_STOP
    return char == COMMENT and index > start and text[index - 1] in BLANKS


def read_block_scalar(cur: Cursor, parent_indent: int) -> tuple[str, str]:
    """Read a literal (`|`) or folded (`>`) scalar.

    The content indentation is the first content line's, or the parent's
    plus an explicit indicator. Chomping is clip (the default), strip
    (`-`) or keep (`+`).

    Args:
        cur: The cursor, on the indicator.
        parent_indent: The indentation of the containing node.

    Returns:
        The value and the style.
    """
    style = LITERAL if cur.char() == "|" else "folded"
    chomp, explicit = _read_indicators(cur)
    cur.end_of_value()
    content_indent = None
    if explicit is not None:
        content_indent = max(parent_indent, 0) + explicit
    # The content lines, with None for a blank line.
    lines = _content_lines(cur, parent_indent, content_indent)
    trailing = 0
    while lines and lines[-1] is None:
        lines.pop()
        trailing += 1
    if style == LITERAL:
        body = NEWLINE.join("" if line is None else line for line in lines)
    else:
        body = _fold(lines)
    ending = _ending(chomp, trailing, has_lines=bool(lines))
    return (body + ending if lines else ending), style


def _read_indicators(cur: Cursor) -> tuple[str, int | None]:
    # The chomping and indentation indicators after `|` or `>`, in
    # either order; leaves the cursor after them.
    index = cur.pos + 1
    chomp = None
    explicit = None
    while index < cur.size and cur.text[index] in INDICATORS:
        if cur.text[index] in "+-":
            chomp = _chomping(cur, index, chomp)
        else:
            explicit = _indentation(cur, index, explicit)
        index += 1
    cur.pos = index
    return chomp or CLIP, explicit


def _chomping(cur: Cursor, index: int, chomp: str | None) -> str:
    # A chomping indicator, `-` strip or `+` keep; it may appear once.
    if chomp is not None:
        cur.error("a block scalar has two chomping indicators", index)
    return STRIP if cur.text[index] == "-" else KEEP


def _indentation(cur: Cursor, index: int, explicit: int | None) -> int:
    # An indentation digit; it may appear once and is not zero.
    if explicit is not None or cur.text[index] == "0":
        cur.error("a block scalar has an invalid indentation indicator", index)
    return int(cur.text[index])


def _content_lines(
    cur: Cursor, parent_indent: int, content_indent: int | None
) -> list[str | None]:
    # The lines of a block scalar's content, with None for a blank line;
    # leaves the cursor at the end of the last one.
    lines: list[str | None] = []
    start = cur.after_line(cur.pos)
    while start < cur.size:
        end = cur.eol(start)
        line = cur.text[start:end]
        if not line.strip(BLANKS):
            lines.append(None)
        else:
            content_indent = _indent_in(line, parent_indent, content_indent)
            if content_indent is None:
                break
            lines.append(line[content_indent:])
        start = end + 1
    if start - 1 >= cur.pos:
        cur.pos = min(start - 1, cur.size)
    return lines


def _indent_in(
    line: str, parent_indent: int, known: int | None
) -> int | None:
    # The content indentation, or None when the line is outside the
    # block. The first content line gives it when it is not yet known.
    indent = len(line) - len(line.lstrip(SPACE))
    if known is None:
        return indent if indent > parent_indent else None
    return known if indent >= known else None


def _ending(chomp: str, trailing: int, *, has_lines: bool) -> str:
    # The line feeds after a block scalar: clip gives one, strip none,
    # keep all of them. With no content, only keep gives any.
    if not has_lines:
        return NEWLINE * trailing if chomp == KEEP else ""
    if chomp == STRIP:
        return ""
    return NEWLINE * (1 + trailing) if chomp == KEEP else NEWLINE


def _fold(lines: list[str | None]) -> str:
    # Folded text: a line break between two lines becomes a space; each
    # blank line becomes a line break.
    out = []
    newlines = 0
    have_content = False
    for line in lines:
        if line is None:
            newlines += 1
            continue
        if have_content:
            out.append(NEWLINE * newlines if newlines else SPACE)
        else:
            out.append(NEWLINE * newlines)
        out.append(line)
        have_content = True
        newlines = 0
    return "".join(out)
