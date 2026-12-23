# python-kind: library
"""Split the text of a Java file into tokens and comments.

The lexer reads the text after the translation of Unicode escapes
(JLS 3.3), and gives every token and comment its raw position. A lexical
error is a state in the result, never an exception. It reads no Unicode
data: an identifier starts with "$", "_", an ASCII letter or any code
point from U+00A0 up, and goes on with the same and ASCII digits (Java
decision 013). A control character, which includes the C1 characters
U+0080 to U+009F, and a bidirectional-override character are never part
of a name: they are the error "control". A form feed is white space.
"""

__all__ = ["lex"]

import re

from javacheck.syntax.escapes import translate
from javacheck.syntax.lex_numbers import number_end
from javacheck.syntax.lex_text import char_end, string_end, text_block_end
from javacheck.syntax.tokens import (
    KEYWORDS,
    OPERATORS,
    SEPARATORS,
    Comment,
    Lexed,
    Token,
)

MAX_NUMBER = 64
_SPACE = frozenset(" \t\x0c\r\n")
# U+00A0 up, except the bidirectional-override characters (U+202A to
# U+202E and U+2066 to U+2069), which are the error "control" (Java
# decision 005).
_HIGH = "\u00a0-\u2029\u202f-\u2065\u206a-\U0010ffff"
_NAME = re.compile(f"[$_A-Za-z{_HIGH}][$_A-Za-z0-9{_HIGH}]*", re.ASCII)
_CONTROL = re.compile("[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]", re.ASCII)
_DIGIT = re.compile("[0-9]", re.ASCII)
_LINE_END = re.compile("[\r\n]", re.ASCII)
_GREATER = (">>>=", ">>=", ">=")

# One piece read: (class, kind, end), or the name of an error.
_Piece = tuple[str, str, int] | str


def _line_comment(text: str, index: int) -> _Piece:
    found = _LINE_END.search(text, index)
    return "comment", "line", found.start() if found else len(text)


def _block_comment(text: str, index: int) -> _Piece:
    close = text.find("*/", index + 2)
    if close < 0:
        return "lexical"
    kind = "javadoc" if text.startswith("/**", index) and close > index + 2 else "block"
    return "comment", kind, close + 2


def _comment(text: str, index: int) -> _Piece | None:
    if text.startswith("//", index):
        return _line_comment(text, index)
    if text.startswith("/*", index):
        return _block_comment(text, index)
    return None


def _word(text: str, index: int) -> _Piece:
    end = _NAME.match(text, index).end()
    kind = "keyword" if text[index:end] in KEYWORDS else "ident"
    return "token", kind, end


def _number(text: str, index: int) -> _Piece:
    found = number_end(text, index)
    if found is None:
        return "lexical"
    if found[0] - index > MAX_NUMBER:
        return "literal"
    return "token", found[1], found[0]


def _quoted(text: str, index: int) -> _Piece:
    if text.startswith('"""', index):
        end, kind = text_block_end(text, index), "textblock"
    elif text[index] == '"':
        end, kind = string_end(text, index), "string"
    else:
        end, kind = char_end(text, index), "char"
    return "lexical" if end is None else ("token", kind, end)


def _greater(text: str, index: int) -> _Piece:
    for longer in _GREATER:
        if text.startswith(longer, index):
            return "token", "op", index + len(longer)
    return "token", "op", index + 1


def _symbol(text: str, index: int) -> _Piece:
    if text[index] == ">":
        return _greater(text, index)
    for candidate in SEPARATORS:
        if text.startswith(candidate, index):
            return "token", "sep", index + len(candidate)
    for candidate in OPERATORS:
        if text.startswith(candidate, index):
            return "token", "op", index + len(candidate)
    return "lexical"


def _start(text: str, index: int) -> _Piece:
    """Read what starts with a name, a number, a quote or a symbol."""
    char = text[index]
    if _NAME.match(char):
        return _word(text, index)
    if _DIGIT.match(char) or (char == "." and _DIGIT.match(text, index + 1)):
        return _number(text, index)
    if char in "\"'":
        return _quoted(text, index)
    return _symbol(text, index)


def _read(text: str, index: int) -> _Piece:
    char = text[index]
    if _CONTROL.match(char):
        return "control"
    found = _comment(text, index) if char == "/" else None
    return _start(text, index) if found is None else found


def _touches(text: str, end: int) -> bool:
    """Say whether a token starts at end, with nothing between."""
    return (
        end < len(text)
        and text[end] not in _SPACE
        and not text.startswith(("//", "/*"), end)
    )


def _token(text: str, offsets: tuple[int, ...], start: int, piece: _Piece) -> Token:
    _, kind, end = piece
    single = kind == "op" and end - start == 1 and text[start] == ">"
    return Token(
        kind,
        text[start:end],
        offsets[start],
        offsets[end],
        single and _touches(text, end),
    )


def _skip(text: str, index: int) -> int:
    while index < len(text) and text[index] in _SPACE:
        index += 1
    return index


def lex(raw: str) -> Lexed:
    """Split a text into tokens and comments. It never raises.

    Args:
        raw: The decoded text of a file, with its CR characters kept.

    Returns:
        The tokens, the comments, and the first error, if any. An
        escape that is malformed gives the error "escape", for the
        escape is the cause of any error at the end of the text before
        it. A numeric literal over 64 characters gives "literal".
    """
    found = translate(raw)
    text, offsets = found.text, found.offsets
    tokens: list[Token] = []
    comments: list[Comment] = []
    index = _skip(text, 0)
    while index < len(text):
        piece = _read(text, index)
        if isinstance(piece, str):
            kind = "escape" if found.error is not None and piece == "lexical" else piece
            return Lexed(tuple(tokens), tuple(comments), kind, offsets[index])
        if piece[0] == "comment":
            start, end = offsets[index], offsets[piece[2]]
            comments.append(Comment(piece[1], raw[start:end], start, end))
        else:
            tokens.append(_token(text, offsets, index, piece))
        index = _skip(text, piece[2])
    error = "escape" if found.error is not None else None
    return Lexed(tuple(tokens), tuple(comments), error, found.error)
