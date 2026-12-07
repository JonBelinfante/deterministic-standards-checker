# python-kind: library
"""The one entry point of the syntax module: bytes in, a result out."""

__all__ = ["Parsed", "parse"]

import ast
from dataclasses import dataclass

from pythoncheck.syntax import decode, errors, kind, newer, tokens, tree


@dataclass(frozen=True)
class Parsed:
    """Everything the rules need to know about the syntax of a file.

    Attributes:
        decoded: The text and the faults of the bytes.
        profile: The profile the file declares, or None.
        tokens: The tokens, or None when the text could not be read or
            has a newer form. The tokens of such a file differ between
            Pythons, so no rule reads them (Python decision 005).
        newer: The forms newer than Python 3.12 that the file uses.
        tree: The tree result, or None when no tree was tried.
        error: Why the file does not parse (STRUCT-001), or None.
    """

    decoded: decode.Decoded
    profile: str | None
    tokens: tokens.Tokens | None
    newer: tuple[newer.NewerForm, ...]
    tree: tree.Tree | None
    error: errors.ParseError | None

    @property
    def module(self) -> ast.Module | None:
        """The syntax tree, or None when the tree rules do not apply.

        Returns:
            The tree of the file, or None.
        """
        return self.tree.module if self.tree else None


def parse(data: bytes) -> Parsed:
    """Read the syntax of a file.

    Nothing here raises for any bytes.

    Args:
        data: The bytes of the file.

    Returns:
        The profile, tokens, newer forms and tree, or the one error.
    """
    decoded = decode.decode(data)
    if not decoded.valid:
        return Parsed(decoded, None, None, (), None, None)
    profile = kind.read(decoded.text)
    if decoded.null:
        error = errors.ParseError(decoded.null[0], 0, "syntax")
        return Parsed(decoded, profile, None, (), None, error)
    split = tokens.tokenise(decoded.text)
    return with_tokens(decoded, profile, split)


def with_tokens(
    decoded: decode.Decoded, profile: str | None, split: tokens.Tokens
) -> Parsed:
    """Finish the result once the text has been split into tokens.

    Args:
        decoded: The decoded.
        profile: The profile.
        split: The split.

    Returns:
        The result, with its tree, its newer forms or its error.
    """
    forms = newer.find(split.tokens)
    if forms:
        return Parsed(decoded, profile, None, forms, None, None)
    over = tree.limit_error(split.tokens)
    if over:
        return Parsed(decoded, profile, split, (), None, over)
    built = tree.build(decoded.text)
    error = built.error or split.error
    return Parsed(decoded, profile, split, (), built, error)
