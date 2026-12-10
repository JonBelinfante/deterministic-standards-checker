# python-kind: library
"""INT: what the modules of the family's rules share.

The constructs that make a script interactive, and the escape
sequences that colour output, found in the syntax tree (decision 030).
"""
from __future__ import annotations

__all__ = [
    "colour_findings",
    "declared",
    "interactive_calls",
    "prompt_constructs",
]

import re

from bashcheck.commands import (
    calls,
    effective_command,
    has_short_option,
    literal,
)
from bashcheck.header import Field, header_of
from bashcheck.libraries import INTERACTIVE_FUNCTIONS
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding
from bashcheck.sources import SourceFile
from bashcheck.statements import iter_parts

_TERMINAL = "/dev/tty"
# An escape character followed by `[`: how colour and style are written.
_ESCAPE = re.compile(r"(?:\\033|\\e|\\x1[bB]|\\u001[bB]|\x1b)\[")
_STYLES = frozenset(
    {"setaf", "setab", "bold", "sgr0", "smso", "rmso", "rev", "dim"}
)
_LEAVES = ("lit", "sq", "ansic")


def declared(source: SourceFile) -> Field | None:
    """Find the `# Interactive:` line of a file.

    Args:
        source: The file being judged.

    Returns:
        The field, or None.
    """
    return header_of(source).interactive


def _tree_prompts(node: Node) -> list[tuple[int, int, str]]:
    """Find a `select` menu or a word `/dev/tty` at one node.

    Args:
        node: The node.

    Returns:
        (line, column, what it is) for each.
    """
    found = []
    if node.kind == "select":
        found.append((node.line, node.col, "a `select` menu"))
    found += [
        (word.line, word.col, "the terminal `/dev/tty`")
        for word in node.words()
        if word is not None and literal(word) == _TERMINAL
    ]
    return found


def prompt_constructs(tree: Outline) -> list[tuple[int, int, str]]:
    """Find what asks a person for input, apart from the library.

    That is a `read -p`, a `select`, and any word `/dev/tty`.

    Args:
        tree: The parsed script.

    Returns:
        (line, column, what it is) for each, in source order.
    """
    found = []
    for node in tree.walk():
        found += _tree_prompts(node)
    for node in calls(tree):
        name, args = effective_command(node)
        if name == "read" and any(has_short_option(arg, "p") for arg in args):
            found.append((node.line, node.col, "a `read -p` prompt"))
    return sorted(found)


def interactive_calls(tree: Outline) -> list[Node]:
    """Find the calls of the functions of `interactive.sh`.

    Args:
        tree: The parsed script.

    Returns:
        The commands.
    """
    return [
        node
        for node in calls(tree)
        if effective_command(node)[0] in INTERACTIVE_FUNCTIONS
    ]


def _is_colour_command(node: Node) -> bool:
    """Say whether a command is `tput` with a colour or style.

    Args:
        node: The command.

    Returns:
        True if it is.
    """
    name, args = effective_command(node)
    return name == "tput" and any(literal(arg) in _STYLES for arg in args)


def _word_escapes(word) -> list[Finding]:
    """Find the escape sequences in the parts of one word.

    Args:
        word: The word.

    Returns:
        The findings.
    """
    return [
        Finding(
            part.line,
            part.col,
            "colour is written with `paint`, not an escape sequence",
        )
        for part in iter_parts(word.parts)
        if part.kind in _LEAVES and _ESCAPE.search(part.text)
    ]


def _escapes(node: Node) -> list[Finding]:
    """Find the escape sequences in the words of one node.

    Args:
        node: The node.

    Returns:
        The findings.
    """
    found = []
    for word in (word for word in node.words() if word is not None):
        found += _word_escapes(word)
    return found


def colour_findings(tree: Outline) -> list[Finding]:
    """Find colour that is written without `paint`.

    That is an escape sequence in the text of a word, or `tput` with a
    colour or a style.

    Args:
        tree: The parsed script.

    Returns:
        The findings.
    """
    found = []
    for node in tree.walk():
        found += _escapes(node)
    found += [
        Finding(
            node.line,
            node.col,
            "colour is written with `paint`, not with `tput`",
        )
        for node in calls(tree)
        if _is_colour_command(node)
    ]
    return sorted(found, key=lambda finding: (finding.line, finding.column))
