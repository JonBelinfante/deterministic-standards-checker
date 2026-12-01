# python-kind: library
"""Split the text of a file into tokens, with character columns."""

__all__ = ["Token", "Tokens", "tokenise"]

from dataclasses import dataclass
import io
import tokenize

from pythoncheck.syntax import errors


@dataclass(frozen=True)
class Token:
    """One token.

    Attributes:
        kind: The name of the token type, such as NAME or OP.
        text: The text of the token.
        start: The (line, column) where it starts, counted from (1, 0).
        end: The (line, column) where it ends.
    """

    kind: str
    text: str
    start: tuple[int, int]
    end: tuple[int, int]


@dataclass(frozen=True)
class Tokens:
    """The tokens of a file, or the one error that stopped the split.

    Attributes:
        tokens: The tokens, in order. It is empty when there is an
            error, so that the result is the same on every interpreter.
        error: The error, or None.
    """

    tokens: tuple[Token, ...]
    error: errors.ParseError | None


def tokenise(text: str) -> Tokens:
    """Split text into tokens.

    A fault is a result and never an exception.

    Args:
        text: The text of the file, with LF line endings.

    Returns:
        The tokens, or the error.
    """
    found = []
    try:
        for item in tokenize.generate_tokens(io.StringIO(text).readline):
            kind = tokenize.tok_name[item.type]
            found.append(Token(kind, item.string, item.start, item.end))
    except (tokenize.TokenError, SyntaxError, SystemError, ValueError):
        # Python 3.12 raises a SystemError for some broken files, and the
        # positions of the others differ between versions by whole lines. So
        # the position is not trusted: it is line 1, column 0.
        return Tokens((), errors.ParseError(1, 0, "tokens"))
    return Tokens(tuple(found), None)
