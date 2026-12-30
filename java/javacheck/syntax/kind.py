# python-kind: library
"""The kind a file declares on its first line (Java decision 002).

The first line is exactly `// java-kind: application`, `// java-kind:
library` or `// java-kind: test`. The line ends at the first CR or LF.
Nothing may follow the kind word, and letter case matters. The kind is
read from the decoded text before the lexer runs, so a file that does
not parse still has its kind. The checker never infers a kind.
"""

__all__ = ["KINDS", "PREFIX", "read_kind"]

PREFIX = "// java-kind: "
KINDS = ("application", "library", "test")


def read_kind(text: str) -> str | None:
    """Read the declaration on the first line of a text.

    Args:
        text: The decoded text, without a byte order mark.

    Returns:
        "application", "library" or "test", or None when the first line
        is anything else.
    """
    end = len(text)
    for mark in ("\n", "\r"):
        found = text.find(mark)
        if 0 <= found < end:
            end = found
    line = text[:end]
    if not line.startswith(PREFIX):
        return None
    word = line[len(PREFIX) :]
    return word if word in KINDS else None
