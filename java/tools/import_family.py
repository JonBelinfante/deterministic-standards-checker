#!/usr/bin/env python3
# python-kind: script
"""Copy one family of rules from the approved file into `rules.json`.

Each row of `docs/rules-approved.json` is copied unchanged, with its
stage and profiles, so the data holds the approved words and no other
(PRD F10). The stage is never worked out here: it is the approved one
(design 4.9). Rules of the family that are already in the data are
replaced, and every rule stays in the order of the approved file.

Usage:
    python3.12 -B -m tools.import_family NAME [NAME...]

A name is a family such as `DOC`, or one rule such as `DOC-001`.

Run from java/.

Exit codes:
    0  the data is written.
    2  the name or a file is not valid.
"""

__all__ = [
    "APPROVED",
    "DASH",
    "ENCODING",
    "FAMILY",
    "ID",
    "ROOT",
    "RULES",
    "TEXT_RULES",
    "chosen",
    "dump",
    "main",
    "merge",
]

import argparse
import json
from pathlib import Path
import sys

from javacheck import catalogue

DASH = "-"
ID = "id"
FAMILY = "family"
TEXT_RULES = "rules"
ENCODING = "utf-8"

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"
RULES = ROOT / "javacheck" / "data" / "rules.json"


def chosen(
    approved: dict[str, object], names: list[str]
) -> list[dict[str, object]]:
    """Pick the approved rows that the names ask for.

    Args:
        approved: The decoded approved file.
        names: Families such as `DOC`, or rules such as `DOC-001`, with
            or without the prefix.

    Returns:
        The rows, unchanged, in the order of the approved file.

    Raises:
        ValueError: A name matches no row.
    """
    prefix = catalogue.ID_PREFIX
    wanted = set()
    for name in names:
        short = name.removeprefix(prefix)
        found = {
            row[ID]
            for row in approved[TEXT_RULES]
            if short in (row[FAMILY], row[ID].removeprefix(prefix))
        }
        if not found:
            raise ValueError(f"no rule or family {name}")
        wanted |= found
    return [row for row in approved[TEXT_RULES] if row[ID] in wanted]


def merge(
    data: dict[str, object], approved: dict[str, object], names: list[str]
) -> dict[str, object]:
    """Put the approved rows of some names into the data.

    Args:
        data: The decoded `rules.json`.
        approved: The decoded approved file.
        names: Families such as `DOC`, or rules such as `DOC-001`.

    Returns:
        The data, with those rows replaced and every rule in the order
        of the approved file.
    """
    added = {row[ID]: row for row in chosen(approved, names)}
    pool = {rule[ID]: rule for rule in data[TEXT_RULES]} | added
    order = [row[ID] for row in approved[TEXT_RULES]]
    rules = sorted(
        pool.values(),
        key=lambda rule: order.index(rule[ID]) if rule[ID] in order else -1,
    )
    return {**data, TEXT_RULES: rules}


def _braced(item: dict[str, object]) -> str:
    # Write a small object on one line, with a space inside the braces.
    #
    # Args:
    #     item: The object.
    #
    # Returns:
    #     The text, as in the shipped file.
    return (
        "{ "
        + ", ".join(
            f"{json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}"
            for key, value in item.items()
        )
        + " }"
    )


def dump(data: dict[str, object]) -> str:
    """Write the data in one fixed layout, with one rule on each line.

    Args:
        data: The data.

    Returns:
        The text of the file.
    """
    principles = ",\n".join(
        "    " + _braced(item) for item in data["principles"]
    )
    rules = ",\n".join(
        "    " + json.dumps(item, ensure_ascii=False)
        for item in data[TEXT_RULES]
    )
    body = f"[\n{rules}\n  ]" if rules else "[]"
    standard = _braced(data["standard"])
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
        approved = json.loads(APPROVED.read_text(encoding=ENCODING))
        data = json.loads(RULES.read_text(encoding=ENCODING))
        merged = merge(data, approved, args.names)
        catalogue.Catalogue(merged)
    except (OSError, ValueError, catalogue.CatalogueError) as error:
        print(f"import_family: {error}", file=sys.stderr)
        return 2
    RULES.write_text(dump(merged), encoding=ENCODING)
    return 0


if __name__ == "__main__":
    sys.exit(main())
