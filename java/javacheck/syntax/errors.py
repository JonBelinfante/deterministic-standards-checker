# python-kind: library
"""The named states of failure of the syntax module.

Each kind has one fixed message, so that no message ever quotes the file
(design, section 4.10). A file that does not parse is reported at line
1, column 1, and the detail names only the kind (Java decision 005).
"""

__all__ = ["KINDS", "ParseError", "describe"]

from dataclasses import dataclass

KINDS = {
    "encoding": "the bytes are not valid UTF-8",
    "lexical": "the text cannot be split into Java tokens",
    "escape": "a Unicode escape is malformed",
    "control": "a control character stands outside a comment or literal",
    "syntax": "Java 21 does not accept this syntax",
    "nesting": "the nesting is deeper than the checker reads",
    "literal": "a literal is longer than the checker reads",
    "module": "a module declaration is not an ordinary compilation unit",
    "newer": "the file uses syntax newer than Java 21",
}


@dataclass(frozen=True, init=False)
class ParseError:
    """A file that cannot be read as an ordinary Java 21 file.

    Attributes:
        kind: One of the keys of KINDS. It holds no value from the file.
    """

    kind: str

    def __init__(self, kind: str) -> None:
        """Make an error of a named kind.

        Args:
            kind: One of the keys of KINDS.

        Raises:
            ValueError: The kind is not one of KINDS.
        """
        if kind not in KINDS:
            raise ValueError("unknown kind of parse error")
        object.__setattr__(self, "kind", kind)


def describe(error: ParseError) -> str:
    """Give the fixed message for a kind of error.

    Args:
        error: The error to describe.

    Returns:
        The message, which never contains any text of the file.
    """
    return KINDS[error.kind]
