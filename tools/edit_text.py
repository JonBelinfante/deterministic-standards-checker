#!/usr/bin/env python3
# python-kind: script
"""Replace exact text in a file, and refuse when it is unclear.

Usage:
    python3 tools/edit_text.py FILE OLD NEW [--all]
    python3 tools/edit_text.py FILE --json PAIRS.json

The first form makes one replacement. The second makes many: PAIRS.json
is a JSON list of [old, new] pairs, and "-" reads it from standard
input. OLD must appear exactly once unless `--all` is given. With
several pairs, nothing is written unless every pair applies. The tool
prints how many replacements were made in each file.

Exit codes:
    0  the replacements were made.
    1  the edit was refused and nothing was written.
    2  a usage error.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
import sys

ENCODING = "utf-8"
SHOWN = 70
EXIT_OK = 0
EXIT_REFUSED = 1


class RefusedError(Exception):
    """The edit was not made."""


def apply(text: str, pairs: list[list[str]], *,
          replace_all: bool = False) -> tuple[str, int]:
    """Make each replacement, or refuse.

    Args:
        text: The text to change.
        pairs: The `[old, new]` pairs, applied in order.
        replace_all: Allow an OLD that appears more than once.

    Returns:
        The new text and the number of replacements.

    Raises:
        RefusedError: A pair is empty, missing or ambiguous.
    """
    count = 0
    for old, new in pairs:
        if old == "":
            raise RefusedError("OLD is empty")
        found = text.count(old)
        if found == 0:
            raise RefusedError(f"not found: {old[:SHOWN]!r}")
        if found > 1 and not replace_all:
            raise RefusedError(
                f"found {found} times (use --all, or add context): "
                f"{old[:SHOWN]!r}"
            )
        text = text.replace(old, new)
        count += found
    return text, count


def read_pairs(source: str) -> list[list[str]]:
    """Read the replacement pairs from a file or from standard input.

    Args:
        source: A path, or "-" for standard input.

    Returns:
        The pairs.
    """
    if source == "-":
        return json.load(sys.stdin)
    with open(source, encoding=ENCODING) as handle:
        return json.load(handle)


def parse(argv: Sequence[str]) -> tuple[argparse.Namespace, list[list[str]]]:
    """Read the command line.

    Args:
        argv: The arguments after the program name.

    Returns:
        The options and the replacement pairs.
    """
    parser = argparse.ArgumentParser(
        prog="edit_text", description="Replace exact text in a file."
    )
    parser.add_argument("file")
    parser.add_argument("old", nargs="?")
    parser.add_argument("new", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    if args.json:
        return args, read_pairs(args.json)
    if args.old is not None and args.new is not None:
        return args, [[args.old, args.new]]
    parser.error("give OLD and NEW, or --json PAIRS")
    return args, []


def main(argv: Sequence[str] | None = None) -> int:
    """Make the edit that the command line asks for.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    args, pairs = parse(sys.argv[1:] if argv is None else argv)
    try:
        with open(args.file, encoding=ENCODING, newline="") as handle:
            text = handle.read()
        text, count = apply(text, pairs, replace_all=args.all)
    except (RefusedError, OSError) as problem:
        print(f"edit_text: {problem}", file=sys.stderr)
        return EXIT_REFUSED
    with open(args.file, "w", encoding=ENCODING, newline="") as handle:
        handle.write(text)
    print(f"{args.file}: {count} replacement(s)")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
