# python-kind: library
"""The forms that are newer than Java 21, found by name (Java decision 005).

STRUCT-002 names six: `_` as an unnamed variable or pattern, a string
template, a compact source file, `import module`, a statement before
`super(...)` or `this(...)`, and a primitive type in a pattern,
`instanceof` or `switch`. The grammar raises the refusal "newer" for
three of them (a compact source file, `import module` and a statement
before `super(...)`), where it meets them. This module finds the other
three, in the tokens or in the text, after the file was refused. It is
only asked about a file that does not parse, so no Java 21 file is ever
taken for a newer one.

A primitive type in a `switch` is found only as a pattern: `case int i`.
Which type a selector has is not in the syntax.
"""

__all__ = [
    "as_java21",
    "find_all_in_tokens",
    "find_in_tokens",
    "template_at",
]

from javacheck.syntax.tokens import Token

_PRIMITIVES = frozenset(
    ("boolean", "byte", "short", "char", "int", "long", "float", "double")
)
_LEADERS = ("instanceof", "case")


def _primitive_after(tokens: tuple[Token, ...], index: int) -> int | None:
    """Give the index of a primitive type that a leader introduces, or None.

    An array of a primitive type is a reference type, and stays Java 21.
    """
    at = index + 1
    if at < len(tokens) and tokens[at].text == "final":
        at += 1
    if at >= len(tokens) or tokens[at].text not in _PRIMITIVES:
        return None
    follower = tokens[at + 1].text if at + 1 < len(tokens) else ""
    return None if follower in ("[", ".") else at


def find_in_tokens(tokens: tuple[Token, ...]) -> int | None:
    """Find the first `_` or primitive pattern.

    Args:
        tokens: The tokens of a file that does not parse.

    Returns:
        The raw offset of the first token of the first form, or None.
    """
    for index, token in enumerate(tokens):
        if token.kind == "keyword" and token.text == "_":
            return token.start
        if token.kind == "keyword" and token.text in _LEADERS:
            found = _primitive_after(tokens, index)
            if found is not None:
                return tokens[found].start
    return None


def _is_underscore(token: Token) -> bool:
    return token.kind == "keyword" and token.text == "_"


def find_all_in_tokens(tokens: tuple[Token, ...]) -> tuple[int, ...]:
    """Find every `_` and every primitive pattern, as token indexes.

    Args:
        tokens: The tokens of a file that does not parse.

    Returns:
        The index of each such token, in order.
    """
    found: list[int] = []
    for index, token in enumerate(tokens):
        if _is_underscore(token):
            found.append(index)
        elif token.kind == "keyword" and token.text in _LEADERS:
            at = _primitive_after(tokens, index)
            if at is not None:
                found.append(at)
    return tuple(found)


def _opening_bracket(tokens: tuple[Token, ...], index: int) -> int | None:
    """Find the `(` that is still open at a token, or None."""
    depth = 0
    for back in range(index - 1, -1, -1):
        text = tokens[back].text
        depth += (text == ")") - (text == "(")
        if depth < 0:
            return back
    return None


def _stands_alone_in_a_pattern(tokens: tuple[Token, ...], index: int) -> bool:
    """Say whether `_` is a whole component of a record pattern or a call.

    The bracket around it follows a name, as `Point(` and `Box<A>(` do. A
    parameter list of a lambda follows no name.
    """
    before = tokens[index - 1].text if index > 0 else ""
    after = tokens[index + 1].text if index + 1 < len(tokens) else ""
    if before not in ("(", ",") or after not in (",", ")"):
        return False
    opening = _opening_bracket(tokens, index)
    if opening is None or opening == 0:
        return False
    leader = tokens[opening - 1]
    return leader.kind == "ident" or leader.text == ">"


def as_java21(
    tokens: tuple[Token, ...], found: tuple[int, ...]
) -> tuple[Token, ...]:
    """Turn the newer forms into names, so the rest of the file can be read.

    A primitive type becomes a type name and `_` becomes a name. An `_`
    that is a whole component of a record pattern becomes a type name
    and a name.

    Args:
        tokens: The tokens of a file that does not parse.
        found: The indexes from `find_all_in_tokens`.

    Returns:
        The tokens, with those at `found` replaced.
    """
    chosen = set(found)
    result: list[Token] = []
    for index, token in enumerate(tokens):
        if index not in chosen:
            result.append(token)
            continue
        if _is_underscore(token) and _stands_alone_in_a_pattern(tokens, index):
            result.append(Token("ident", "Object", token.start, token.end))
        text = "_" if _is_underscore(token) else "Object"
        result.append(Token("ident", text, token.start, token.end))
    return tuple(result)


def template_at(text: str, offset: int) -> bool:
    """Say whether the quote at an offset opens a string template.

    A string template has `\\{` in a string or a text block, which Java
    21 does not accept, so the lexer stops at it.

    Args:
        text: The decoded text.
        offset: The raw offset where the lexer stopped.

    Returns:
        True when a string or text block starts there and holds `\\{`
        before it ends.
    """
    if not text.startswith('"', offset):
        return False
    block = text.startswith('"""', offset)
    return _escapes_a_brace(text, offset + (3 if block else 1), block)


def _escapes_a_brace(text: str, index: int, block: bool) -> bool:
    """Say whether `\\{` comes before the end of the string or text block."""
    while index < len(text):
        char = text[index]
        if char == "\\":
            if text.startswith("{", index + 1):
                return True
            index += 2
            continue
        if text.startswith('"""', index) if block else char in '"\r\n':
            return False
        index += 1
    return False
