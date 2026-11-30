# python-kind: library
"""Split the text of a file into tokens, with character columns."""

import io
import tokenize
from dataclasses import dataclass

from pythoncheck.syntax import errors

__all__ = ["Token", "Tokens", "tokenise"]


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
        tokens: The tokens, in order. It is empty when there is an error, so
            that the result is the same on every interpreter.
        error: The error, or None.
    """

    tokens: tuple[Token, ...]
    error: errors.ParseError | None


def tokenise(text: str) -> Tokens:
    """Split text into tokens. A fault is a result and never an exception.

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
    except tokenize.TokenError as error:
        return Tokens((), fault(error.args[1], "tokens"))
    except SyntaxError as error:
        where = (error.lineno or 1, max((error.offset or 1) - 1, 0))
        return Tokens((), fault(where, "tokens"))
    return Tokens(tuple(found), None)


def fault(where: tuple[int, int], kind: str) -> errors.ParseError:
    """Make an error from a position that the tokenizer gave.

    Args:
        where: The (line, column) of the fault.
        kind: One of the kinds of errors.

    Returns:
        The error, with a line of at least 1 and a column of at least 0.
    """
    line, column = where
    return errors.ParseError(max(line, 1), max(column, 0), kind)
