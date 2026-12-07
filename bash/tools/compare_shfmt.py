#!/usr/bin/env python3
# python-kind: script
"""Compare the outline with the parse made by shfmt.

Usage:
    python3 -B -m tools.compare_shfmt FILE...

Run it from `bash/`. shfmt is an independent parser. This is a
development check only, and not part of the checker. For each file,
both parsers produce the same list of (kind, line, column) facts, and
the lists must be equal: every compound command, function, simple
command, pipeline or list operator, and here-document. A file that one
parser rejects must be rejected by both.

Exit codes:
    0  the two parsers agree on every file.
    1  they disagree on a file.
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

from bashcheck.outline.parser import parse
from bashcheck.outline.pieces import ParseError

SHFMT_SECONDS = 60
EXIT_OK = 0
EXIT_DIFFER = 1
CALL = "call"
IF = "if"
FOR = "for"
LOOP = "loop"
OP = "op"
HEREDOC = "heredoc"
POSITION = "Position"
POS = "Pos"
OPPOS = "OpPos"
SIMPLE_CALL = "CallExpr"
LINE = "Line"
COLUMN = "Col"
ENCODING = "utf-8"
SHOWN = 6
SHFMT_KINDS = {
    "IfClause": IF,
    "WhileClause": LOOP,
    "ForClause": FOR,
    "CaseClause": "case",
    "Block": "group",
    "Subshell": "subshell",
    "FuncDecl": "function",
    "ArithmCmd": "arith",
    "TestClause": "test",
    SIMPLE_CALL: CALL,
    "DeclClause": CALL,
    "LetClause": CALL,
}
LOOP_NAMES = {"while": LOOP, "until": LOOP, "for": FOR, "select": FOR}
PLAIN_KINDS = ("case", "group", "subshell", "function", "arith", "test")


def place(node: dict[str, dict[str, int]], key: str) -> tuple[int, int]:
    """Read the line and column of a position in a shfmt node.

    Args:
        node: The node.
        key: The name of the position.

    Returns:
        The line and the column.
    """
    return node[key][LINE], node[key][COLUMN]


def shfmt_fact(node: dict[str, object]) -> tuple[str, int, int] | None:
    """Make the fact of one shfmt node.

    Args:
        node: The node.

    Returns:
        The kind, line and column of the node, or None.
    """
    kind = node.get("Type")
    if "ThenPos" in node and POSITION in node:
        # An if, or an elif: shfmt leaves the type tag off nested elif
        # nodes.
        return (IF, *place(node, POSITION))
    empty_call = not node.get("Args") and not node.get("Assigns")
    if kind == "BinaryCmd":
        return (OP, *place(node, OPPOS))
    if kind not in SHFMT_KINDS or (kind == SIMPLE_CALL and empty_call):
        return None
    return (SHFMT_KINDS[kind], *place(node, POS))


def heredoc_fact(node: dict[str, object]) -> tuple[str, int, int] | None:
    """Make the fact of a here-document in a shfmt node.

    Args:
        node: The node.

    Returns:
        The kind, line and column of the here-document, or None.
    """
    if not node.get("Hdoc"):
        return None
    where = node["N"][POS] if node.get("N") else node[OPPOS]
    return (HEREDOC, where[LINE], where[COLUMN])


def collect(node: object, facts: list[tuple[str, int, int]]) -> None:
    """Add the facts of a shfmt node and of everything under it.

    Args:
        node: The node, or a list, or a value.
        facts: The facts so far. They are added to.
    """
    if isinstance(node, dict):
        found = (shfmt_fact(node), heredoc_fact(node))
        facts.extend(fact for fact in found if fact is not None)
        for value in node.values():
            collect(value, facts)
    elif isinstance(node, list):
        for value in node:
            collect(value, facts)


def from_shfmt(
    text: str,
) -> tuple[list[tuple[str, int, int]] | None, str | None]:
    """Parse a text with shfmt.

    Args:
        text: The Bash source.

    Returns:
        The facts and None, or None and the error.
    """
    run = subprocess.run(
        ["shfmt", "-ln", "bash", "--to-json"],
        input=text,
        capture_output=True,
        text=True,
        check=False,
        timeout=SHFMT_SECONDS,
    )
    if run.returncode != 0:
        return None, run.stderr.strip()
    facts: list[tuple[str, int, int]] = []
    collect(json.loads(run.stdout), facts)
    return sorted(facts), None


def plain_facts(node: object) -> list[tuple[str, int, int]]:
    """Make the facts of an outline node of a plain kind.

    Args:
        node: The outline node.

    Returns:
        The facts, which are empty for any other kind.
    """
    if node.kind in LOOP_NAMES:
        return [(LOOP_NAMES[node.kind], node.line, node.col)]
    if node.kind in PLAIN_KINDS:
        return [(node.kind, node.line, node.col)]
    return []


def kind_facts(node: object) -> list[tuple[str, int, int]]:
    """Make the facts of one outline node, by its kind.

    Args:
        node: The outline node.

    Returns:
        The facts.
    """
    if node.kind == "simple":
        has_words = node.assigns or node.words_
        return [(CALL, node.line, node.col)] if has_words else []
    if node.kind == IF:
        return [(IF, branch.line, branch.col) for branch in node.branches]
    if node.kind in ("pipeline", "andor"):
        return [(OP, line, col) for line, col in node.op_pos]
    return plain_facts(node)


def from_outline(
    text: str,
) -> tuple[list[tuple[str, int, int]] | None, str | None]:
    """Parse a text with the outline.

    Args:
        text: The Bash source.

    Returns:
        The facts and None, or None and the error.
    """
    try:
        tree = parse(text)
    except ParseError as error:
        return None, str(error)
    facts: list[tuple[str, int, int]] = []
    for node in tree.walk():
        facts += kind_facts(node)
        facts += [
            (HEREDOC, redirect.line, redirect.col)
            for redirect in node.redirs
            if redirect.heredoc is not None
        ]
    return sorted(facts), None


def readable_text(path: str) -> str | None:
    """Read the text of a file, unless it is to be skipped.

    A file is skipped when it is not UTF-8, or has CRLF or a byte-order
    mark. Those belong to PRS-002, not to the outline.

    Args:
        path: The file.

    Returns:
        The text, or None when the file is skipped.
    """
    try:
        text = Path(path).read_bytes().decode(ENCODING)
    except UnicodeDecodeError:
        return None
    if "\r" in text or text.startswith("﻿"):
        return None
    return text


def disagree_on_rejection(
    path: str, shfmt_error: str | None, outline_error: str | None
) -> int:
    """Compare the rejections of the two parsers.

    A file that one parser rejects must be rejected by both.

    Args:
        path: The file.
        shfmt_error: The error of shfmt, or None.
        outline_error: The error of the outline, or None.

    Returns:
        1 when only one of them rejects the file, else 0.
    """
    if (shfmt_error is None) == (outline_error is None):
        return 0
    shfmt_says = "rejects" if shfmt_error else "accepts"
    outline_says = "rejects" if outline_error else "accepts"
    print(
        f"MISMATCH {path}: shfmt={shfmt_says} outline={outline_says} "
        f"({shfmt_error or outline_error})"
    )
    return 1


def compare(path: str, text: str) -> int:
    """Compare the two parsers on one file.

    Args:
        path: The file.
        text: Its text.

    Returns:
        1 when they disagree on the file, else 0.
    """
    want, shfmt_error = from_shfmt(text)
    got, outline_error = from_outline(text)
    if shfmt_error is not None or outline_error is not None:
        return disagree_on_rejection(path, shfmt_error, outline_error)
    if want == got:
        return 0
    only_shfmt = [fact for fact in want if fact not in got]
    only_outline = [fact for fact in got if fact not in want]
    print(
        f"DIFF {path}\n  only shfmt:   {only_shfmt[:SHOWN]}\n"
        f"  only outline: {only_outline[:SHOWN]}"
    )
    return 1


def main() -> int:
    """Compare the parsers on the files named on the command line.

    Returns:
        The exit code.
    """
    paths = sys.argv[1:]
    bad = 0
    skipped = 0
    for path in paths:
        text = readable_text(path)
        if text is None:
            skipped += 1
        else:
            bad += compare(path, text)
    print(
        f"{len(paths)} files ({skipped} skipped: not UTF-8, CRLF or "
        f"BOM), {bad} differences"
    )
    return EXIT_DIFFER if bad else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
