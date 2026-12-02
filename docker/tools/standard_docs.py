#!/usr/bin/env python3
# python-kind: script
"""Write the rule tables of the Dockerfile standard.

From `dockerfilecheck/data/rules.json`.

Only the text between `<!-- rules:begin ID -->` and `<!-- rules:end ID
-->` is rewritten. A marker that is unclosed, repeated or unknown, or a
table of rules with no marker, is an error, so no rule can be left out
of the document (PRD AC5).

Usage:
    python3 -B -m tools.standard_docs [--check] [DOCUMENT]

The default document is docs/dockerfile-standard.md. With --check the
document is not written, and the exit code is 1 when it would change.
Run from docker/. This is the Dockerfile checker's own copy of the
pattern (docs/decisions/001-independent-of-bash.md).

Exit codes:
    0  the document is written, or is already as it should be.
    1  with --check, the document would change.
    2  the document or the data is not valid.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from dockerfilecheck.catalogue import ID_PREFIX, Catalogue, RuleInfo

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCUMENT = ROOT / "docs" / "dockerfile-standard.md"
BEGIN = "<!-- rules:begin "
END = "<!-- rules:end "
CLOSE = " -->"
HEADER = "| ID | Rule | Why | How to fix | Principle |"
RULER = "|---|---|---|---|---|"
NEWLINE = "\n"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_CHANGED = 1
EXIT_INVALID = 2
SOON = "line {}: "


def marker(line: str, prefix: str) -> str | None:
    """Give the name in a marker line, or None for any other line.

    Args:
        line: The line.
        prefix: The start of a begin or an end marker.

    Returns:
        The name in a marker line, or None for any other line.
    """
    if line.startswith(prefix) and line.endswith(CLOSE):
        return line[len(prefix):-len(CLOSE)]
    return None


def cells(rule: RuleInfo) -> list[str]:
    """Give the cells of the table row of a rule.

    Args:
        rule: The rule.

    Returns:
        The identifier, the text, the reason, the fix and the
        principles.
    """
    return [rule.id.replace(ID_PREFIX, "", 1), rule.text, rule.why,
            rule.fix, ", ".join(rule.principles)]


def table(rules: list[RuleInfo]) -> list[str]:
    """Make the lines of the table for one set of rules.

    Args:
        rules: The rules of the table.

    Returns:
        The header, the ruler and one row for each rule.
    """
    rows = [HEADER, RULER]
    for rule in rules:
        text = " | ".join(cell.replace("|", "\\|") for cell in cells(rule))
        rows.append(f"| {text} |")
    return rows


def table_end(lines: list[str], start: int, name: str) -> int:
    """Find the line of the end marker of a table.

    Args:
        lines: The lines of the document.
        start: The line of the begin marker.
        name: The name of the table.

    Returns:
        The index of the line that closes the table.

    Raises:
        ValueError: The table is never closed.
    """
    for index in range(start + 1, len(lines)):
        if marker(lines[index], END) == name:
            return index
    message = f"line {start + 1}: table {name} is never closed"
    raise ValueError(message)


def group_by_table(catalogue: Catalogue) -> dict[str, list[RuleInfo]]:
    """Group the rules of the catalogue by table.

    Args:
        catalogue: The catalogue.

    Returns:
        The rules of each table, in the order of the catalogue.
    """
    names = dict.fromkeys(rule.table for rule in catalogue.rules)
    return {
        name: [rule for rule in catalogue.rules if rule.table == name]
        for name in names
    }


def table_block(lines: list[str], index: int, end: int,
                group: list[RuleInfo] | None) -> list[str]:
    """Give the lines of a table, rewritten when it has rules.

    Args:
        lines: The lines of the document.
        index: The line of the begin marker.
        end: The line of the end marker.
        group: The rules of the table, or None when it has none yet.

    Returns:
        The lines from the begin marker to the end marker.
    """
    if group is None:
        return lines[index:end + 1]
    return [lines[index], *table(group), lines[end]]


def block_at(lines: list[str], index: int,
             by_table: dict[str, list[RuleInfo]],
             done: set[str]) -> tuple[list[str], int]:
    """Take the next line, or the next whole table, of a document.

    Args:
        lines: The lines of the document.
        index: The line to start at.
        by_table: The rules of each table.
        done: The tables already seen. This one is added.

    Returns:
        The lines to write, and the index of the line after them.

    Raises:
        ValueError: A marker is wrong.
    """
    name = marker(lines[index], BEGIN)
    if name is None:
        if marker(lines[index], END) is not None:
            message = f"line {index + 1}: end marker without a begin"
            raise ValueError(message)
        return [lines[index]], index + 1
    end = table_end(lines, index, name)
    if name in done:
        message = f"line {index + 1}: table {name} appears twice"
        raise ValueError(message)
    done.add(name)
    return table_block(lines, index, end, by_table.get(name)), end + 1


def render(document: str, catalogue: Catalogue) -> str:
    """Rewrite the tables of a document from the catalogue.

    A table that no rule of the catalogue belongs to yet is kept as it
    is written.

    Args:
        document: The text of the standard.
        catalogue: The catalogue.

    Returns:
        The document with each table written from the data.

    Raises:
        ValueError: A marker is wrong, or a table has no marker.
    """
    by_table = group_by_table(catalogue)
    lines = document.split(NEWLINE)
    out: list[str] = []
    done: set[str] = set()
    index = 0
    while index < len(lines):
        block, index = block_at(lines, index, by_table, done)
        out += block
    missing = sorted(set(by_table) - done)
    if missing:
        message = f"tables with rules but no marker: {missing}"
        raise ValueError(message)
    return NEWLINE.join(out)


def unbuilt(document: str, catalogue: Catalogue) -> list[str]:
    """Find the tables that no rule of the catalogue belongs to yet.

    Args:
        document: The text of the standard.
        catalogue: The catalogue.

    Returns:
        The names of the tables.
    """
    built = {rule.table for rule in catalogue.rules}
    names = [marker(line, BEGIN) for line in document.split(NEWLINE)]
    return [name for name in names if name is not None
            and name not in built]


def main() -> int:
    """Write the tables, or check them.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="standard_docs")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("document", nargs="?",
                        default=str(DEFAULT_DOCUMENT))
    arguments = parser.parse_args()
    path = Path(arguments.document)
    current = path.read_text(encoding=ENCODING)
    try:
        generated = render(current, Catalogue.load())
    except ValueError as error:
        print(f"standard_docs: {error}", file=sys.stderr)
        return EXIT_INVALID
    if generated == current:
        return EXIT_OK
    if arguments.check:
        print(f"{path.name} is out of date; run "
              "python3 -B -m tools.standard_docs", file=sys.stderr)
        return EXIT_CHANGED
    with path.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(generated)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
