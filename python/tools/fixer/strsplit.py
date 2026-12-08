#!/usr/bin/env python3
# python-kind: script
"""Split over-long string literals into adjacent ones (LAY-005).

Usage:
    python3.12 -B -m tools.fixer.strsplit FILE...

Every split leaves the syntax tree unchanged, so the text is the same.
black is run before and after. Docstrings and comments are not touched.

Exit codes:
    0  every file was handled.
    1  a file was refused, or black is missing.
    2  the arguments were not valid.
"""

import argparse
import ast
from collections.abc import Iterator, Sequence
import re
import sys

from tools.fixer import common

LIMIT = 79
SHORTEST = 30
MARGIN = 14
STEP = 4
EXIT_OK = 0
EXIT_REFUSED = 1
LITERAL = re.compile(r"""(?s)^([rRbBfF]{0,2})("|')(.*)\2$""")
BRACES = re.compile(r"[{}]")
TRIPLES = ('"""', "'''")
FORMAT = "f"


def _cut_points(body: str, *, formatted: bool) -> Iterator[int]:
    # Give each place after a space that is outside a replacement.
    depth = 0
    for index, char in enumerate(body):
        if formatted and char in "{}":
            depth += 1 if char == "{" else -1
        elif char == " " and depth == 0 and index + 1 < len(body):
            yield index + 1


def _chunks(body: str, width: int, *, formatted: bool) -> list[str]:
    # Cut a body into chunks of about the width.
    out: list[str] = []
    start, best = 0, None
    for point in [*_cut_points(body, formatted=formatted), len(body)]:
        if point - start > width and best:
            out.append(body[start:best])
            start = best
        best = point
    out.append(body[start:])
    return out


def _literal(prefix: str, quote: str, text: str) -> str:
    # Write one piece, without an `f` that it does not need.
    if FORMAT in prefix.lower() and not BRACES.search(text):
        prefix = prefix.replace(FORMAT, "").replace("F", "")
    return prefix + quote + text + quote


def _pieces(segment: str, width: int) -> list[str] | None:
    # Split the source of one literal, or give none.
    match = LITERAL.match(segment)
    if not match or common.NEWLINE in segment:
        return None
    prefix, quote, body = match.groups()
    triple = segment.removeprefix(prefix).startswith(TRIPLES)
    if triple:
        return None
    chunks = _chunks(body, width, formatted=FORMAT in prefix.lower())
    if len(chunks) == 1:
        return None
    return [_literal(prefix, quote, chunk) for chunk in chunks]


def _is_text(node: ast.AST) -> bool:
    # Say whether a node is a string or an f-string.
    if isinstance(node, ast.JoinedStr):
        return True
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def _skipped(tree: ast.Module) -> set[int]:
    # Docstrings, and the parts inside an f-string.
    skip = {id(node) for node in common.docstring_nodes(tree)}
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            skip |= {id(child) for child in ast.walk(node)
                     if child is not node}
    return skip


def _candidates(source: str) -> list[ast.expr]:
    # Find the one-line strings that sit on a line that is too long.
    tree = ast.parse(source)
    skip = _skipped(tree)
    lines = source.split(common.NEWLINE)
    return [
        node for node in ast.walk(tree)
        if _is_text(node) and id(node) not in skip
        and node.lineno == node.end_lineno
        and len(lines[node.lineno - 1]) > LIMIT
    ]


def _replaced(source: str, node: ast.expr, parts: list[str]) -> str | None:
    # Put the pieces in, with brackets only if they are needed.
    lines = source.split(common.NEWLINE)
    line = lines[node.lineno - 1]
    raw = line.encode()
    head = raw[: node.col_offset].decode()
    tail = raw[node.end_col_offset:].decode()
    indent = len(line) - len(line.lstrip())
    joined = (common.NEWLINE + " " * (indent + STEP)).join(parts)
    wanted = ast.dump(ast.parse(source))
    for text in (joined, f"({joined})"):
        changed = [*lines]
        changed[node.lineno - 1] = head + text + tail
        new = common.NEWLINE.join(changed)
        try:
            same = ast.dump(ast.parse(new)) == wanted
        except SyntaxError:
            same = False
        if same:
            return new
    return None


def _split_one(source: str, done: set[tuple[int, str]]) -> str | None:
    # Split the last string that can be split and was not tried.
    lines = source.split(common.NEWLINE)
    ordered = sorted(_candidates(source),
                     key=lambda node: (-node.lineno, -node.col_offset))
    for node in ordered:
        line = lines[node.lineno - 1]
        segment = line.encode()[node.col_offset: node.end_col_offset].decode()
        if (node.lineno, segment) in done:
            continue
        done.add((node.lineno, segment))
        indent = len(line) - len(line.lstrip())
        parts = _pieces(segment, max(SHORTEST, LIMIT - indent - MARGIN))
        new = _replaced(source, node, parts) if parts else None
        if new:
            return new
    return None


def _split_file(path: str) -> tuple[int, bool]:
    # Split the strings of one file; say how many and if it was kept.
    old = common.read(path)
    source = common.run_black(old)
    done: set[tuple[int, str]] = set()
    count = 0
    while new := _split_one(source, done):
        source, count = new, count + 1
    source = common.run_black(source)
    if common.shape(path, old) != common.shape(path, source):
        print("REFUSED (differs):", path)
        return count, False
    common.write(path, source)
    return count, True


def main(argv: Sequence[str] | None = None) -> int:
    """Split the long strings of each file.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="strsplit")
    parser.add_argument("files", nargs="+")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        results = [_split_file(path) for path in arguments.files]
    except common.FixerError as problem:
        print(f"strsplit: {problem}", file=sys.stderr)
        return EXIT_REFUSED
    total = sum(count for count, _ in results)
    print(total, "strings split in", len(results), "files")
    return EXIT_OK if all(kept for _, kept in results) else EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
