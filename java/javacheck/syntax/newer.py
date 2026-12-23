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

__all__ = ["find_in_tokens", "template_at"]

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
