# python-kind: library
"""Helpers shared by the tests of the 0.2.0 amendments."""

__all__ = ["LIBRARY", "count", "in_class", "source_of"]

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import parse

LIBRARY = "library"


def source_of(
    text: str, kind: str = LIBRARY, path: str = "A.java"
) -> Source:
    """Make the source of a file with a kind line and a package.

    Args:
        text: The text after the package line.
        kind: The declared kind.
        path: The path of the file.

    Returns:
        The source.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{text}\n".encode()
    return Source(path, data, parse.parse(data, None, path))


def count(rule: type[base.Rule], text: str, kind: str = LIBRARY) -> int:
    """Count the findings of a rule on a file.

    Args:
        rule: The rule class.
        text: The text after the package line.
        kind: The declared kind.

    Returns:
        The number of findings.
    """
    return len(rule().check(source_of(text, kind)).findings)


def in_class(members_text: str) -> str:
    """Wrap members in a class.

    Args:
        members_text: The members.

    Returns:
        The source of the class.
    """
    return f"public class A {{\n{members_text}\n}}"
