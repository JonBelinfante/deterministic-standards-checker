# python-kind: library
"""Build the syntax tree of a file, or give one named error.

Python limits how deep a file may nest, and the limits differ between
versions: a chain of 20,000 additions parses on Python 3.14 and fails on 3.12.
So the checker has limits of its own, below the lowest of them, and it applies
them to the tokens before it parses (Python decision 005).
"""

import ast
import sys
import warnings
from dataclasses import dataclass

from pythoncheck.syntax import errors, tokens

__all__ = ["LIMITS", "Tree", "build", "limit_error"]

LIMITS = {
    "bracket depth": 100,
    "indent depth": 50,
    "tokens in a logical line": 5000,
    "elif clauses": 1000,
    "integer digits": 4000,
}
INT_MAX_DIGITS = 4300


@dataclass(frozen=True)
class Tree:
    """The syntax tree of a file, or the one error that stopped it.

    Attributes:
        module: The tree, or None when there is an error.
        error: The error, or None.
    """

    module: ast.Module | None
    error: errors.ParseError | None


def limit_error(found: tuple[tokens.Token, ...]) -> errors.ParseError | None:
    """Find the first place where a file passes a limit of the checker.

    Args:
        found: The tokens of the file.

    Returns:
        The error, or None when the file is within every limit.
    """
    state = {"bracket": 0, "indent": 0, "line": 0, "elif": 0}
    for token in found:
        kind = limit_kind(token, state)
        if kind:
            return errors.ParseError(token.start[0], token.start[1], kind)
    return None


def limit_kind(token: tokens.Token, state: dict) -> str | None:
    """Update the counts for a token and say which limit it passes."""
    state["line"] = 0 if token.kind == "NEWLINE" else state["line"] + 1
    state["bracket"] += bracket_step(token)
    state["indent"] += {"INDENT": 1, "DEDENT": -1}.get(token.kind, 0)
    state["elif"] += token.kind == "NAME" and token.text == "elif"
    if token.kind == "NUMBER" and digit_count(token.text) > digit_limit():
        return "integer"
    return "nesting" if passes_a_limit(state) else None


def digit_limit() -> int:
    """Give the most digits an integer literal may have."""
    return LIMITS["integer digits"]


def passes_a_limit(state: dict) -> bool:
    """Is any count over its limit?"""
    return (
        state["bracket"] > LIMITS["bracket depth"]
        or state["indent"] > LIMITS["indent depth"]
        or state["line"] > LIMITS["tokens in a logical line"]
        or state["elif"] > LIMITS["elif clauses"]
    )


def bracket_step(token: tokens.Token) -> int:
    """Give 1 for an opening bracket, -1 for a closing one and 0 otherwise."""
    if token.kind != "OP":
        return 0
    return {"(": 1, "[": 1, "{": 1, ")": -1, "]": -1, "}": -1}.get(token.text, 0)


def digit_count(text: str) -> int:
    """Count the digits of a number, whatever its base."""
    return sum(character.isalnum() for character in text)


def build(text: str) -> Tree:
    """Parse the text. Warnings are discarded and nothing is run.

    Args:
        text: The text of the file, with LF line endings.

    Returns:
        The tree, or the error. A fault is a result and never an exception.
    """
    sys.set_int_max_str_digits(INT_MAX_DIGITS)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return Tree(ast.parse(text), None)
    except SyntaxError as error:
        # The column of a syntax error differs between Python versions by up
        # to two characters, so only the line is reported (Python decision
        # 005). The column is 0.
        return Tree(None, errors.ParseError(error.lineno or 1, 0, "syntax"))
    except (RecursionError, MemoryError):
        return Tree(None, errors.ParseError(1, 0, "nesting"))
    except ValueError:
        return Tree(None, errors.ParseError(1, 0, "syntax"))
