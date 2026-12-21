#!/usr/bin/env python3
# python-kind: script
"""Write the rule tables of the Bash standard.

From `bashcheck/data/rules.json`.

Only the text between `<!-- rules:begin ID -->` and `<!-- rules:end ID
-->` is rewritten. A marker that is unclosed, repeated or unknown, or a
table of rules with no marker, is an error, so no rule can be left out
of the document (PRD AC5).

Usage:
    python3 -B -m tools.standard_docs [--check] [DOCUMENT]

The default document is docs/bash-standard.md. With --check the
document is not written, and the exit code is 1 when it would change.
Run from bash/.

Exit codes:
    0  the document is written, or is already as it should be.
    1  with --check, the document would change.
    2  the document or the data is not valid.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from bashcheck.catalogue import Catalogue, RuleInfo

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCUMENT = ROOT / "docs" / "bash-standard.md"
BEGIN = "<!-- rules:begin "
END = "<!-- rules:end "
CLOSE = " -->"
HEADER = "| ID | Rule | Why | How to fix | Principle | Profile |"
RULER = "| --- | --- | --- | --- | --- | --- |"
ID_PREFIX = "BSH-"
TIER_LABELS = {"medium": "**Medium and large.** ", "large": "**Large only.** "}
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
        The identifier, the text with its tier, the reason, the fix, the
        principles and the profile.
    """
    text = TIER_LABELS.get(rule.tiers, "") + rule.text
    return [rule.id.replace(ID_PREFIX, "", 1), text, rule.why, rule.fix,
            ", ".join(rule.principles), rule.profile]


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
                group: list[RuleInfo]) -> list[str]:
    """Give the lines of a table, written from its rules.

    Args:
        lines: The lines of the document.
        index: The line of the begin marker.
        end: The line of the end marker.
        group: The rules of the table.

    Returns:
        The lines from the begin marker to the end marker.
    """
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
    if name not in by_table:
        message = f"line {index + 1}: no rules belong to table {name}"
        raise ValueError(message)
    end = table_end(lines, index, name)
    if name in done:
        message = f"line {index + 1}: table {name} appears twice"
        raise ValueError(message)
    done.add(name)
    return table_block(lines, index, end, by_table[name]), end + 1


def render(document: str, catalogue: Catalogue) -> str:
    """Rewrite the tables of a document from the catalogue.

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
