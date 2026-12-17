#!/usr/bin/env python3
# python-kind: script
"""Copy one family of rules from the standard into `rules.json`.

The rule text, reason, fix, principles and profiles are read from the
table of the family in `docs/markdown-standard.md`, so the data holds
the approved text and no other (PRD F10). The stage comes from section
4.9 of the solution design. Rules of the family that are already in
the data are replaced.

Usage:
    python3.12 -B -m tools.import_family NAME [NAME...]

A name is a family such as `DOC`, or one rule such as `DOC-001`.

Run from markdown/.

Exit codes:
    0  the data is written.
    2  the family or the document is not valid.
"""

import argparse
import json
from pathlib import Path
import sys

from markdowncheck import catalogue

DASH = "-"
ID = "id"
TEXT_RULES = "rules"
ENCODING = "utf-8"

ROOT = Path(__file__).resolve().parent.parent
STANDARD = ROOT / "docs" / "markdown-standard.md"
RULES = ROOT / "markdowncheck" / "data" / "rules.json"
BEGIN = "<!-- rules:begin "
END = "<!-- rules:end "
CLOSE = " -->"
COLUMNS = 6
TABLE_HEAD = 3
ESCAPED_BAR = "\x00"
STRUCTURE_STAGE = 3
CODE_STAGE = 4
FIX_CELL = 3
PRINCIPLES_CELL = 4
PROFILES_CELL = 5
INPUT_RULES = frozenset(
    {"LAY-001", "LAY-002", "LAY-003", "LAY-004", "STRUCT-001", "STRUCT-002",
     "STRUCT-009"}
)
FORMAT_FAMILIES = frozenset({"LAY", "HDR", "CMT"})
STRUCTURE_FAMILIES = frozenset(
    {"STRUCT", "IMP", "NAME", "TYPE", "DOC", "CLS", "DATA"}
)


def stage_of(short_id: str) -> int:
    """Give the reporting stage of a rule (design 4.9).

    Args:
        short_id: The identifier without the prefix, such as `LAY-005`.

    Returns:
        1 for input, 2 for format, 3 for structure and 4 for constructs.
    """
    family = short_id.split(DASH)[0]
    if short_id in INPUT_RULES:
        return 1
    if family in FORMAT_FAMILIES or short_id == "NAME-009":
        return 2
    return STRUCTURE_STAGE if family in STRUCTURE_FAMILIES else CODE_STAGE


def split_row(line: str) -> list[str]:
    """Split a table row at its bars.

    `\\|` is a bar inside a cell.

    Args:
        line: The line.

    Returns:
        A table row at its bars.
    """
    parts = line.replace("\\|", ESCAPED_BAR).split("|")
    return [part.replace(ESCAPED_BAR, "|").strip() for part in parts[1:-1]]


def profiles_of(cell: str) -> list[str]:
    """Read the profiles column: `all`, or letters such as `S, L`.

    Args:
        cell: The cell.

    Returns:
        The profiles column: `all`, or letters such as `S, L`.
    """
    if cell == "all":
        return list(catalogue.PROFILE_LETTERS)
    return [letter.strip() for letter in cell.split(",")]


def rows_of(document: str, family: str) -> list[dict[str, object]]:
    """Read the rules of one family from the standard.

    Args:
        document: The text of the standard.
        family: The family, such as `DOC`.

    Returns:
        One entry of `rules.json` for each row of its table.

    Raises:
        ValueError: The family has no table, or a row is not valid.
    """
    lines = document.split("\n")
    try:
        start = lines.index(f"{BEGIN}{family}{CLOSE}")
        stop = lines.index(f"{END}{family}{CLOSE}")
    except ValueError:
        raise ValueError(f"no table for family {family}") from None
    found = []
    for line in lines[start + TABLE_HEAD:stop]:
        cells = split_row(line)
        if len(cells) != COLUMNS or not cells[0].startswith(family + DASH):
            raise ValueError(f"not a rule of {family}: {line[:60]}")
        found.append(entry(cells, family))
    return found


def entry(cells: list[str], family: str) -> dict[str, object]:
    """Make the entry of `rules.json` for the cells of one row.

    Args:
        cells: The cells.
        family: The family.

    Returns:
        The entry of `rules.json` for the cells of one row.
    """
    short = cells[0]
    return {
        ID: catalogue.ID_PREFIX + short,
        "family": family,
        "stage": stage_of(short),
        "principles": [
            item.strip() for item in cells[PRINCIPLES_CELL].split(",")
        ],
        "text": cells[1],
        "why": cells[2],
        "fix": cells[FIX_CELL],
        "profiles": profiles_of(cells[PROFILES_CELL]),
    }


def family_order(document: str) -> list[str]:
    """List the families in the order of their tables in the document.

    Args:
        document: The document.

    Returns:
        The families in the order of their tables in the document.
    """
    return [
        line[len(BEGIN):-len(CLOSE)]
        for line in document.split("\n")
        if line.startswith(BEGIN) and line.endswith(CLOSE)
    ]


def merge(data: dict[str, object], document: str, names: list[str]) -> dict[
    str, object
]:
    """Put the rules of some families, or some rules, into the data.

    Args:
        data: The decoded `rules.json`.
        document: The text of the standard.
        names: Families such as `DOC`, or rules such as `DOC-001`.

    Returns:
        The data, with those rules replaced and every rule in the order
        of the document.
    """
    order = family_order(document)
    added = {}
    for name in names:
        family = name.split(DASH)[0]
        for rule in rows_of(document, family):
            if name in (family, rule[ID][len(catalogue.ID_PREFIX):]):
                added[rule[ID]] = rule
    kept = [rule for rule in data[TEXT_RULES] if rule[ID] not in added]
    rules = sorted(
        kept + list(added.values()),
        key=lambda raw: (order.index(raw["family"]), raw[ID]),
    )
    return {**data, TEXT_RULES: rules}


def dump(data: dict[str, object]) -> str:
    """Write the data in one fixed layout, with one rule on each line.

    Args:
        data: The data.

    Returns:
        The text of the file.
    """
    principles = ",\n".join(
        "    " + json.dumps(item, ensure_ascii=False)
        for item in data["principles"]
    )
    rules = ",\n".join(
        "    " + json.dumps(item, ensure_ascii=False)
        for item in data[TEXT_RULES]
    )
    body = f"[\n{rules}\n  ]" if rules else "[]"
    standard = json.dumps(data["standard"])
    return (
        "{\n"
        f'  "standard": {standard},\n'
        f'  "constitutionVersion": {data["constitutionVersion"]},\n'
        f'  "principles": [\n{principles}\n  ],\n'
        f'  "rules": {body}\n'
        "}\n"
    )


def main() -> int:
    """Copy the families and rules named on the command line.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="import_family")
    parser.add_argument("names", nargs="+")
    args = parser.parse_args()
    try:
        document = STANDARD.read_text(encoding=ENCODING)
        data = json.loads(RULES.read_text(encoding=ENCODING))
        merged = merge(data, document, args.names)
        catalogue.Catalogue(merged)
    except (OSError, ValueError, catalogue.CatalogueError) as error:
        print(f"import_family: {error}", file=sys.stderr)
        return 2
    RULES.write_text(dump(merged), encoding=ENCODING)
    return 0


if __name__ == "__main__":
    sys.exit(main())
