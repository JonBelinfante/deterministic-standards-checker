# python-kind: library
"""The one entry point of the syntax module: bytes in, a result out.

This is the skeleton's placeholder. It decodes the text and parses
nothing. The parser builder replaces it, and keeps the names `parse`,
`Parsed`, `decoded.text`, `profile` and `error`, which the rest of the
checker reads.
"""

__all__ = ["Decoded", "Parsed", "parse"]

from dataclasses import dataclass


@dataclass(frozen=True)
class Decoded:
    """The text of a file.

    Attributes:
        text: The text with LF line endings, empty if not valid UTF-8.
    """

    text: str


@dataclass(frozen=True)
class Parsed:
    """Everything the rules need to know about the syntax of a file.

    Attributes:
        decoded: The text of the file.
        profile: The profile the file declares, or None.
        error: Why the file does not parse, or None.
    """

    decoded: Decoded
    profile: str | None
    error: str | None


def parse(data: bytes) -> Parsed:
    """Read the syntax of a file.

    Args:
        data: The bytes of the file.

    Returns:
        The text, or an error when the bytes are not valid UTF-8.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return Parsed(Decoded(""), None, "encoding")
    return Parsed(Decoded(text.replace("\r\n", "\n")), None, None)
