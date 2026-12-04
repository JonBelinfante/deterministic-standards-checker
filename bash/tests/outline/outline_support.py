# python-kind: library
"""What the test modules of the syntax tree share."""
from __future__ import annotations

__all__ = [
    "HERE",
    "ROOT",
    "DATA",
    "read",
    "tree",
    "kinds",
    "fn",
]

from pathlib import Path

from bashcheck import outline


HERE = Path(__file__).absolute().parent

ROOT = HERE.parents[1]

DATA = ROOT / "tests" / "data"


def read(*parts: str) -> str:
    """Read a file of the test data.

    Args:
        *parts: The path below the data folder.

    Returns:
        The text.
    """
    return DATA.joinpath(*parts).read_text(encoding="utf-8")


def tree(text: str) -> outline.Outline:
    """Parse a text.

    Args:
        text: The text.

    Returns:
        The outline.
    """
    return outline.parse(text)


def kinds(parsed: outline.Outline, kind: str) -> list[outline.Node]:
    """Find the nodes of one kind.

    Args:
        parsed: The outline.
        kind: The kind.

    Returns:
        The nodes.
    """
    return [node for node in parsed.walk() if node.kind == kind]


def fn(parsed: outline.Outline, name: str) -> outline.Node:
    """Find a function by its name.

    Args:
        parsed: The outline.
        name: The name.

    Returns:
        The function node.
    """
    return next(
        node for node in kinds(parsed, "function") if node.name == name
    )
