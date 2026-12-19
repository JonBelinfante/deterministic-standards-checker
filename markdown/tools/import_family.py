#!/usr/bin/env python3
# python-kind: script
"""Copy the rows of a family or a rule into `rules.json`.

The rows are read from `docs/rules-approved.json` and copied unchanged,
stages included (design 4.9), so the data holds the approved text and
no other (PRD F10). Rows that are already in the data are replaced, and
the rows are kept in the order of the approved file. When a name is not
valid, nothing is written.

Usage:
    python3.12 -B -m tools.import_family NAME [NAME...]

A name is a family such as `FILE`, or one rule such as `FILE-001` or
`MKD-FILE-001`.

Run from markdown/.

Exit codes:
    0  the data is written.
    2  a name, the approved file or the data is not valid.
"""

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import sys

from markdowncheck import catalogue

ID = "id"
FAMILY = "family"
TEXT_RULES = "rules"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "docs" / "rules-approved.json"
RULES = ROOT / "markdowncheck" / "data" / "rules.json"

BETWEEN = ",\n"

type Row = dict[str, object]


def names_of(row: Row) -> tuple[object, ...]:
    """List the names that select one approved row.

    Args:
        row: The row.

    Returns:
        Its family, its short identifier and its full identifier.
    """
    full = str(row[ID])
    return (row[FAMILY], full.removeprefix(catalogue.ID_PREFIX), full)


def chosen(rows: list[Row], names: Sequence[str]) -> set[object]:
    """Find the identifiers of the rows that some names select.

    Args:
        rows: The approved rows.
        names: Families such as `FILE`, or rules such as `FILE-001`.

    Returns:
        The full identifiers of the selected rows.

    Raises:
        ValueError: A name selects no approved row.
    """
    found: set[object] = set()
    for name in names:
        selected = {row[ID] for row in rows if name in names_of(row)}
        if not selected:
            raise ValueError(f"no approved family or rule is called {name}")
        found |= selected
    return found


def merge(data: Row, rows: list[Row], names: Sequence[str]) -> Row:
    """Put the approved rows of families, or of rules, into the data.

    Args:
        data: The decoded `rules.json`.
        rows: The approved rows, in the order of the approved file.
        names: Families such as `FILE`, or rules such as `FILE-001`.

    Returns:
        The data, with those rows replaced and every row in the order of
        the approved file.

    Raises:
        ValueError: A name selects no approved row, or the data holds a
            rule that is not approved.
    """
    approved = {row[ID]: row for row in rows}
    held = {row[ID]: row for row in data[TEXT_RULES]}
    check_approved(held, approved)
    held.update((name, approved[name]) for name in chosen(rows, names))
    order = list(approved)
    ordered = sorted(held, key=order.index)
    return {**data, TEXT_RULES: [held[name] for name in ordered]}


def check_approved(held: Row, approved: Row) -> None:
    """Refuse data that holds a rule with no approved row.

    Args:
        held: The rows of the data, by identifier.
        approved: The approved rows, by identifier.

    Raises:
        ValueError: A rule of the data is not in the approved file.
    """
    unknown = sorted(str(name) for name in set(held) - set(approved))
    if unknown:
        raise ValueError(f"not in the approved file: {', '.join(unknown)}")


def inline(value: object) -> str:
    """Write one value on one line, in the layout of the approved file.

    Args:
        value: A string, a number, a list of them or a flat object.

    Returns:
        The JSON text of the value.
    """
    if not isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    members = ", ".join(
        f"{inline(key)}: {inline(item)}" for key, item in value.items()
    )
    return f"{{ {members} }}"


def block(row: Row) -> str:
    """Write one rule row, with one key on each line.

    Args:
        row: The row.

    Returns:
        The JSON text of the row, indented as an item of `rules`.
    """
    members = BETWEEN.join(
        f"      {inline(key)}: {inline(value)}" for key, value in row.items()
    )
    return f"    {{\n{members}\n    }}"


def dump(data: Row) -> str:
    """Write the data in one fixed layout, that of the approved file.

    Args:
        data: The data.

    Returns:
        The text of the file.
    """
    principles = BETWEEN.join(
        "    " + inline(item) for item in data["principles"]
    )
    rules = BETWEEN.join(block(row) for row in data[TEXT_RULES])
    body = f"[\n{rules}\n  ]" if rules else "[]"
    return (
        "{\n"
        f'  "standard": {inline(data["standard"])},\n'
        f'  "constitutionVersion": {inline(data["constitutionVersion"])},\n'
        f'  "principles": [\n{principles}\n  ],\n'
        f'  "rules": {body}\n'
        "}\n"
    )


def read(path: Path) -> Row:
    """Read one file of rule data.

    Args:
        path: The file.

    Returns:
        The decoded data.

    Raises:
        OSError: The file cannot be read.
        ValueError: The file is not JSON in UTF-8.
        CatalogueError: The data is not valid rule data.
    """
    data = json.loads(path.read_bytes().decode(ENCODING))
    catalogue.Catalogue(data)
    return data


def main(argv: Sequence[str] | None = None) -> int:
    """Copy the families and rules named on the command line.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="import_family")
    parser.add_argument("names", nargs="+")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        approved = read(APPROVED)
        merged = merge(read(RULES), approved[TEXT_RULES], args.names)
        catalogue.Catalogue(merged)
    except (OSError, ValueError, catalogue.CatalogueError) as error:
        print(f"import_family: {error}", file=sys.stderr)
        return EXIT_USAGE
    RULES.write_bytes(dump(merged).encode(ENCODING))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
