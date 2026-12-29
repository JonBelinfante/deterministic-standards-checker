#!/usr/bin/env python3
# python-kind: script
"""Write the rule tables of the standard.

From `javacheck/data/rules.json`.

Only the text between `<!-- rules:begin FAMILY -->` and `<!-- rules:end
FAMILY -->` is rewritten. A marker that is unclosed, repeated or
unknown, or a family with rules and no marker, is an error, so no rule
can be left out of the document (PRD AC5). A table whose family has no
rules in the data is kept as written.

Usage:
    python3.12 -B -m tools.standard_docs [--check] [DOCUMENT]

The default document is docs/java-standard.md. With --check the
document is not written, and the exit code is 1 when it would change.
Run from java/.

Exit codes:
    0  the document is written, or is already as it should be.
    1  with --check, the document would change.
    2  the document or the data is not valid.
"""

__all__ = [
    "BEGIN",
    "CLOSE",
    "DEFAULT_DOCUMENT",
    "END",
    "HEADER",
    "ROOT",
    "RULER",
    "TABLE_HEAD",
    "escape",
    "group_by_family",
    "main",
    "marker",
    "profiles_text",
    "render",
    "row",
    "table",
    "table_block",
    "table_end",
]

import argparse
from pathlib import Path
import sys

from javacheck import catalogue

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCUMENT = ROOT / "docs" / "java-standard.md"
BEGIN = "<!-- rules:begin "
END = "<!-- rules:end "
CLOSE = " -->"
HEADER = "| ID | Rule | Why | How to fix | Principle | Profiles |"
TABLE_HEAD = 3
RULER = "| --- | --- | --- | --- | --- | --- |"


def marker(line: str, prefix: str) -> str | None:
    """Give the name in a marker line, or None for any other line.

    Args:
        line: The line.
        prefix: The prefix.

    Returns:
        The name in a marker line, or None for any other line.
    """
    if line.startswith(prefix) and line.endswith(CLOSE):
        return line[len(prefix) : -len(CLOSE)]
    return None


def profiles_text(letters: tuple[str, ...]) -> str:
    """Write the profiles of a rule as the standard does.

    Args:
        letters: The letters.

    Returns:
        The profiles, as the standard writes them.
    """
    if letters == catalogue.PROFILE_LETTERS:
        return "all"
    return ", ".join(letters)


def row(rule: catalogue.RuleInfo) -> str:
    """Make the line of the table for one rule.

    Args:
        rule: The rule.

    Returns:
        The line of the table for one rule.
    """
    short = rule.id[len(catalogue.ID_PREFIX) :]
    cells = [
        short,
        rule.text,
        rule.why,
        rule.fix,
        ", ".join(rule.principles),
        profiles_text(rule.profiles),
    ]
    return "| " + " | ".join(escape(cell) for cell in cells) + " |"


def table(rules: list[object], existing: list[str]) -> list[str]:
    """Make the lines of the table for a family.

    A row of the document whose rule is in the data is written from the
    data. A row whose rule is not built yet is kept as written, so a
    family that is built in parts keeps its whole table.

    Args:
        rules: The rules of the family that are in the data.
        existing: The rows of the table as the document has them.

    Returns:
        The header, the ruler and one row for each rule.
    """
    made = {rule.id[len(catalogue.ID_PREFIX) :]: row(rule) for rule in rules}
    rows = [HEADER, RULER]
    for line in existing:
        short = line.split("|")[1].strip()
        rows.append(made.pop(short, line))
    return rows + list(made.values())


def escape(cell: str) -> str:
    """Escape the bars of a cell so that they are not column breaks.

    Args:
        cell: The cell.

    Returns:
        The cell, with its bars escaped.
    """
    return cell.replace("|", "\\|")


def table_end(lines: list[str], start: int, name: str) -> int:
    """Find the line that closes the table opened at a line.

    Args:
        lines: The lines.
        start: The place to start from.
        name: The name.

    Returns:
        The line that closes the table opened at a line.
    """
    for index in range(start + 1, len(lines)):
        if marker(lines[index], BEGIN) is not None:
            raise ValueError(f"line {index + 1}: table {name} is not closed")
        if marker(lines[index], END) == name:
            return index
        if marker(lines[index], END) is not None:
            raise ValueError(f"line {index + 1}: unexpected end marker")
    raise ValueError(f"line {start + 1}: table {name} is not closed")


def group_by_family(data: catalogue.Catalogue) -> dict[str, list[object]]:
    """Group the rules of the catalogue by family.

    Args:
        data: The catalogue.

    Returns:
        The rules of each family, in the order of the catalogue.
    """
    families = dict.fromkeys(rule.family for rule in data.rules)
    return {
        family: [rule for rule in data.rules if rule.family == family]
        for family in families
    }


def table_block(
    lines: list[str], index: int, end: int, group: list[object] | None
) -> list[str]:
    """Give the lines of a table, rewritten when its family has rules.

    Args:
        lines: The lines of the document.
        index: The line of the begin marker.
        end: The line of the end marker.
        group: The rules of the family, or None when it has none.

    Returns:
        The lines from the begin marker to the end marker.
    """
    if group is None:
        return lines[index : end + 1]
    rows = table(group, lines[index + TABLE_HEAD : end])
    return [lines[index], *rows, lines[end]]


def render(document: str, data: catalogue.Catalogue) -> str:
    """Rewrite the tables of a document from the catalogue.

    Args:
        document: The text of the standard.
        data: The catalogue.

    Returns:
        The document with each table that has rules written from the
        data.

    Raises:
        ValueError: A marker is wrong, or a family has no table.
    """
    by_family = group_by_family(data)
    lines = document.split("\n")
    out: list[str] = []
    done: set[str] = set()
    index = 0
    while index < len(lines):
        name = marker(lines[index], BEGIN)
        if name is None:
            if marker(lines[index], END) is not None:
                raise ValueError(f"line {index + 1}: unexpected end marker")
            out.append(lines[index])
            index += 1
            continue
        end = table_end(lines, index, name)
        if name in done:
            raise ValueError(f"line {index + 1}: table {name} appears twice")
        done.add(name)
        out += table_block(lines, index, end, by_family.get(name))
        index = end + 1
    missing = sorted(set(by_family) - done)
    if missing:
        raise ValueError(f"families with rules but no table: {missing}")
    return "\n".join(out)


def main() -> int:
    """Write the tables, or check them.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="standard_docs")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("document", nargs="?", default=str(DEFAULT_DOCUMENT))
    args = parser.parse_args()
    path = Path(args.document)
    try:
        before = path.read_text(encoding="utf-8")
        after = render(before, catalogue.Catalogue.load())
    except (OSError, ValueError, catalogue.CatalogueError) as error:
        print(f"standard_docs: {error}", file=sys.stderr)
        return 2
    if after == before:
        return 0
    if args.check:
        print(f"{path.name} would change", file=sys.stderr)
        return 1
    path.write_text(after, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
