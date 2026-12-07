# python-kind: library
"""Facts about regular expression patterns (RE rules).

This is the only module that imports `re`. It compiles a pattern that is
written as a literal, treating it as data: the pattern is never matched
against anything. The answer must be the same on Python 3.12, 3.13 and
3.14, so two cases are fixed by the checker and not left to the
interpreter:

* `\\z` was added in Python 3.14 and is an error before it. It counts
  as a pattern that does not compile, on every interpreter.
* A pattern that nests parentheses more than 100 deep does not compile,
  because the depth at which `re` runs out of stack differs between
  versions.

A fuzz run of 230,000 random patterns found no other difference between
3.12, 3.13 and 3.14 (Python decision 005).
"""

__all__ = ["MAX_DEPTH", "catastrophic", "compiles", "max_depth"]

from collections.abc import Iterator
import re
import warnings

CLOSE = "close"
OPEN = "open"

MAX_DEPTH = 100
NEWER_ESCAPES = frozenset("z")
DIGITS = frozenset("0123456789")
WHITESPACE = frozenset(" \t\n\r\v\f")


def as_text(pattern: str | bytes) -> str:
    """Give a pattern as text, so that one scanner reads both kinds.

    Args:
        pattern: The pattern.

    Returns:
        A pattern as text, so that one scanner reads both kinds.
    """
    if isinstance(pattern, bytes):
        return pattern.decode("latin-1")
    return pattern


def tokens(
    text: str, *, verbose: bool = False
) -> Iterator[tuple[str, str]]:
    """Split a pattern into the few kinds of token that the checks need.

    The kinds are "open" and "close" for a parenthesis, "class" for a
    character class, "escape" with the escaped character, "quant" with
    whether the repeat has no upper bound, and "atom" for anything else.
    A `(?#...)` comment gives nothing. In verbose mode a `#` comment and
    white space give nothing either.

    Args:
        text: The pattern.
        verbose: Whether the pattern is compiled with `re.VERBOSE`.

    Yields:
        Pairs of the kind and its value.
    """
    index = 0
    while index < len(text):
        kind, value, index = next_token(text, index, verbose=verbose)
        if kind:
            yield kind, value


def next_token(text: str, index: int, *, verbose: bool) -> tuple[object, ...]:
    """Read one token at an index.

    Give its kind, value and the next index.

    Args:
        text: The text.
        index: The place to start from.
        verbose: Whether the source compiles it with `re.VERBOSE`.

    Returns:
        One token at an index.
    """
    char = text[index]
    if char == "\\":
        return "escape", text[index + 1 : index + 2], index + 2
    if char in "[)":
        return bracket_token(text, index)
    if char == "(":
        return open_token(text, index)
    return plain_token(text, index, verbose=verbose)


def bracket_token(text: str, index: int) -> tuple[object, ...]:
    """Read a character class, or a closing parenthesis.

    Args:
        text: The text.
        index: The place of the `[` or the `)`.

    Returns:
        The kind of token, its text and the index after it.
    """
    if text[index] == "[":
        return "class", "", class_end(text, index)
    return CLOSE, "", index + 1


def plain_token(text: str, index: int, *, verbose: bool) -> tuple[object, ...]:
    """Read a comment or white space in verbose mode.

    Otherwise read a repeat or an atom.

    Args:
        text: The text.
        index: The place to start from.
        verbose: Whether the source compiles it with `re.VERBOSE`.

    Returns:
        A comment or white space in verbose mode, or a repeat or atom.
    """
    char = text[index]
    if verbose and char == "#":
        return "", "", line_end(text, index)
    if verbose and char in WHITESPACE:
        return "", "", index + 1
    return repeat_or_atom(text, index)


def repeat_or_atom(text: str, index: int) -> tuple[object, ...]:
    """Read a repeat such as `+` or `{2,}`, or else one plain character.

    Args:
        text: The text.
        index: The place to start from.

    Returns:
        A repeat such as `+` or `{2,}`, or else one plain character.
    """
    found = repeat_end(text, index)
    if found is None:
        return "atom", "", index + 1
    end, unbounded = found
    if text[end : end + 1] in ("?", "+"):
        end += 1
    return "quant", unbounded, end


def open_token(text: str, index: int) -> tuple[object, ...]:
    """Read `(` with its flags, or a `(?#` comment.

    Args:
        text: The text.
        index: The place to start from.

    Returns:
        The kind of token, its text and the index after it.
    """
    if text.startswith("(?#", index):
        end = text.find(")", index)
        return "", "", len(text) if end < 0 else end + 1
    skip = 2 if text.startswith("(?", index) else 1
    return OPEN, "", index + skip


def line_end(text: str, index: int) -> int:
    """Give the index after the line that a comment is on.

    Args:
        text: The text.
        index: The place to start from.

    Returns:
        The index after the line that a comment is on.
    """
    end = text.find("\n", index)
    return len(text) if end < 0 else end + 1


def class_end(text: str, index: int) -> int:
    """Give the index after the `]` that closes a character class.

    A `]` right after `[` or `[^` is a member. An escape is skipped. A
    class that is never closed runs to the end of the pattern.

    Args:
        text: The text.
        index: The place to start from.

    Returns:
        The index after the `]` that closes a character class.
    """
    cursor = index + 1
    cursor += text.startswith("^", cursor)
    cursor += text.startswith("]", cursor)
    while cursor < len(text):
        if text[cursor] == "]":
            return cursor + 1
        cursor += 2 if text[cursor] == "\\" else 1
    return len(text)


def repeat_end(text: str, index: int) -> tuple[object, ...] | None:
    """Read a repeat at an index.

    Give its end and whether it has no upper bound. Give None when the
    character does not start a repeat, so `{` that is not a repeat is a
    plain character, as in `re`.

    Args:
        text: The text.
        index: The place to start from.

    Returns:
        A repeat at an index: its end and whether it has no upper bound.
    """
    char = text[index]
    if char in "*+":
        return index + 1, True
    if char == "?":
        return index + 1, False
    return brace_end(text, index) if char == "{" else None


def brace_end(text: str, index: int) -> tuple[object, ...] | None:
    """Read `{m}`, `{m,}`, `{,n}` or `{m,n}`, or give None.

    Args:
        text: The text.
        index: The place to start from.

    Returns:
        The index after the closing brace and whether the range has no
        upper bound, or None when the braces are not a repeat.
    """
    close = text.find("}", index)
    body = text[index + 1 : close] if close > 0 else ""
    low, comma, high = body.partition(",")
    if not body or not digits(low) or not digits(high):
        return None
    return close + 1, comma == "," and high == ""


def digits(text: str) -> bool:
    """Say whether the text is made of ASCII digits only.

    The empty text is.

    Args:
        text: The text.

    Returns:
        True when the text is made of ASCII digits only.
    """
    return all(char in DIGITS for char in text)


def max_depth(pattern: str | bytes, *, verbose: bool = False) -> int:
    """Find the deepest nesting of parentheses in a pattern.

    Args:
        pattern: The pattern.
        verbose: Whether the pattern is compiled with `re.VERBOSE`.

    Returns:
        0 for a pattern with no group.
    """
    depth = deepest = 0
    for kind, _ in tokens(as_text(pattern), verbose=verbose):
        depth += (kind == OPEN) - (kind == CLOSE and depth > 0)
        deepest = max(deepest, depth)
    return deepest


def compiles(pattern: str | bytes, *, verbose: bool = False) -> bool:
    """Say whether a pattern compiles (RE-004).

    Nothing is matched.

    Args:
        pattern: The pattern, as written in the source.
        verbose: Whether the source compiles it with `re.VERBOSE`.

    Returns:
        True when `re.compile` accepts it, it does not use `\\z`, and it
        does not nest parentheses more than 100 deep.
    """
    if max_depth(pattern, verbose=verbose) > MAX_DEPTH:
        return False
    if uses_newer_escape(pattern, verbose=verbose):
        return False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            re.compile(pattern, re.VERBOSE if verbose else 0)
        except (
            re.error, RecursionError, OverflowError, MemoryError, ValueError
        ):
            return False
    return True


def uses_newer_escape(pattern: str | bytes, *, verbose: bool) -> bool:
    """Say whether a pattern uses an escape.

    Args:
        pattern: The pattern.
        verbose: Whether the source compiles it with `re.VERBOSE`.

    Returns:
        True when a pattern uses an escape that Python 3.12 does not
        know.
    """
    found = tokens(as_text(pattern), verbose=verbose)
    return any(
        kind == "escape" and value in NEWER_ESCAPES for kind, value in found
    )


def catastrophic(pattern: str | bytes, *, verbose: bool = False) -> bool:
    """Say whether a pattern repeats, without a limit.

    The shapes are `(a+)+`, `(a*)*`, `(.*)*`, and the same with `{n,}`,
    with a non-capturing group, or with more than one level. Anything in
    a character class, after a backslash or in a `(?#...)` comment is
    not a repeat.

    Args:
        pattern: The pattern.
        verbose: Whether the source compiles it with `re.VERBOSE`.

    Returns:
        True when the pattern has such a shape.
    """
    inner = [False]
    closed = False
    for kind, value in tokens(as_text(pattern), verbose=verbose):
        if kind == "quant" and value:
            if closed:
                return True
            inner[-1] = True
        if kind == OPEN:
            inner.append(False)
        closed = kind == CLOSE and close_group(inner)
    return False


def close_group(inner: list[object]) -> bool:
    """Close the innermost group.

    Say whether it held an unbounded repeat.

    An unmatched `)` closes nothing. The flag is passed to the group
    around, because a repeat deep inside is inside every group above it.

    Args:
        inner: The inner.

    Returns:
        True when it is, and False when it is not.
    """
    if len(inner) == 1:
        return False
    held = inner.pop()
    inner[-1] = inner[-1] or held
    return held
