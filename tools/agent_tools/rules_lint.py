#!/usr/bin/env python3
# python-kind: script
"""Check the rule entries of a flavour against the admission test.

Usage:
    python3 -B -m tools.agent_tools.rules_lint FLAVOUR
        [--file PATH] [--draft --register PATH] [--root DIR]

With --root, the rule entries are read from another checkout, such as
an agent's worktree. The constitution and the approved rows are still
read from this one, so the checkout cannot change what it is compared
with.

Without --file, the flavour's data/rules.json is checked, and where
the flavour has docs/rules-approved.json every row must equal its row
there.
With --file, that file is checked instead, relative to the root of the
repository. With --draft, each entry also needs `decidable` and
`sources`, and a `reason` when `decidable` is false. --register names
the source register, and every source of a draft entry must be an ID
in it.

Exit codes:
    0  no problems.
    1  at least one problem, each one printed.
    2  an unknown flavour, or a path outside the repository.
    3  a file could not be read as JSON.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterator, Sequence
import json
from pathlib import Path
import re
import sys

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
CONSTITUTION = "docs/deterministic-standards-constitution.md"
HEADING = re.compile(r"(?m)^## (P\d+)\. (.+)$")
RULE_ID = re.compile(r"([A-Z]+-)([A-Z]+)-\d{3}")
STAGES = (1, 2, 3, 4)
WORDS = ("text", "why", "fix")
COMMON_KEYS = frozenset(
    {"id", "family", "stage", "principles", "text", "why", "fix"}
)
DRAFT_KEYS = frozenset({"decidable", "sources", "reason"})
ID = "id"
RULES = "rules"
PRINCIPLES = "principles"
NAME = "name"
DECIDABLE = "decidable"
SOURCES = "sources"


def _read(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding=ENCODING))
    except (OSError, ValueError) as error:
        message = f"cannot read {path.name} as JSON: {error}"
        raise common.CannotRunError(message) from error
    if not isinstance(value, dict) or not isinstance(value.get(RULES), list):
        message = f"{path.name} has no list of rules"
        raise common.CannotRunError(message)
    return value


def _filled(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _header(data: dict[str, object]) -> Iterator[str]:
    standard = data.get("standard")
    record = standard if isinstance(standard, dict) else {}
    if not _filled(record.get(NAME)):
        yield "header: the standard has no name"
    if type(record.get("version")) is not int:
        yield "header: the standard's version is not an integer"
    if type(data.get("constitutionVersion")) is not int:
        yield "header: constitutionVersion is not an integer"


def _known() -> list[dict[str, str]]:
    text = (ROOT / CONSTITUTION).read_text(encoding=ENCODING)
    return [{ID: found[1], NAME: found[2]} for found in HEADING.finditer(text)]


def _identity(entry: dict[str, object], prefix: str) -> Iterator[str]:
    found = RULE_ID.fullmatch(str(entry.get(ID, "")))
    if not found or found[1] != prefix:
        yield f"the id does not have the form {prefix}FAMILY-NNN"
    elif entry.get("family") != found[2]:
        yield "family does not match the id"


def _citations(cited: object, known: list[dict[str, str]]) -> Iterator[str]:
    if not isinstance(cited, list) or not cited:
        yield "cites no principle"
        return
    names = [item[ID] for item in known]
    for item in cited:
        if item not in names:
            yield f"cites an unknown principle: {item}"


def _admission(
    entry: dict[str, object], known: list[dict[str, str]]
) -> Iterator[str]:
    stage = entry.get("stage")
    if type(stage) is not int or stage not in STAGES:
        yield "stage is not 1, 2, 3 or 4"
    yield from _citations(entry.get(PRINCIPLES), known)
    for word in WORDS:
        if not _filled(entry.get(word)):
            yield f"{word} is missing or empty"


def _draft(entry: dict[str, object]) -> Iterator[str]:
    decidable = entry.get(DECIDABLE)
    if type(decidable) is not bool:
        yield "decidable is not true or false"
    elif not decidable and not _filled(entry.get("reason")):
        yield "decidable is false and no reason is given"
    sources = entry.get(SOURCES)
    listed = sources if isinstance(sources, list) else []
    if not listed or not all(_filled(item) for item in listed):
        yield "sources is not a list of source IDs"


def _entry(
    entry: dict[str, object],
    flavour: common.Flavour,
    known: list[dict[str, str]],
    *,
    draft: bool,
) -> Iterator[str]:
    yield from _identity(entry, flavour.rule_prefix)
    yield from _admission(entry, known)
    allowed = COMMON_KEYS | set(flavour.scope_keys)
    if draft:
        yield from _draft(entry)
        allowed |= DRAFT_KEYS
    for key in sorted(set(entry) - allowed):
        yield f"unknown key: {key}"


def _entries(
    rules: list[object], flavour: common.Flavour, *, draft: bool
) -> Iterator[str]:
    known = _known()
    seen: Counter[str] = Counter()
    for number, entry in enumerate(rules, 1):
        if not isinstance(entry, dict):
            yield f"entry {number}: not an object"
            continue
        name = str(entry.get(ID) or f"entry {number}")
        seen[name] += 1
        for problem in _entry(entry, flavour, known, draft=draft):
            yield f"{name}: {problem}"
    for name, count in seen.items():
        if count > 1:
            yield f"{name}: the id is used {count} times"


def _approved(rules: list[object], path: Path) -> Iterator[str]:
    rows = _read(path)[RULES]
    by_id = {
        row.get(ID): row for row in rows if isinstance(row, dict)
    }
    for entry in rules:
        if not isinstance(entry, dict):
            continue
        name = entry.get(ID)
        if name not in by_id:
            yield f"{name}: not in {path.name}"
        elif entry != by_id[name]:
            yield f"{name}: differs from its row in {path.name}"


def _registered(path: Path) -> set[str]:
    try:
        listed = json.loads(path.read_text(encoding=ENCODING))[SOURCES]
        return {str(source[ID]) for source in listed}
    except (OSError, ValueError, TypeError, KeyError) as error:
        message = f"cannot read {path.name} as a source register"
        raise common.CannotRunError(message) from error


def _cited(entry: object) -> list[object]:
    cited = entry.get(SOURCES) if isinstance(entry, dict) else None
    return cited if isinstance(cited, list) else []


def _unregistered(rules: list[object], path: Path) -> Iterator[str]:
    known = _registered(path)
    for entry in rules:
        for item in _cited(entry):
            if _filled(item) and item not in known:
                yield f"{entry.get(ID)}: source not in the register: {item}"


def _problems(
    root: Path,
    flavour: common.Flavour,
    file: str | None,
    register: str | None,
) -> list[str]:
    draft = register is not None
    built = f"{flavour.folder}/{flavour.package}/data/rules.json"
    data = _read(common.inside(root, file or built))
    rules = data[RULES]
    found = list(_header(data))
    if data.get(PRINCIPLES) != _known():
        found.append("header: the principles are not the constitution's")
    found += _entries(rules, flavour, draft=draft)
    if register is not None:
        found += _unregistered(rules, common.inside(root, register))
    approved = ROOT / flavour.folder / "docs" / "rules-approved.json"
    if file is None and approved.is_file():
        found += _approved(rules, approved)
    return found


def main(argv: Sequence[str] | None = None) -> int:
    """Check the rule entries that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="rules_lint", description="Check a flavour's rule entries."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument("--file", metavar="PATH")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--register", metavar="PATH")
    parser.add_argument("--root", type=Path, default=ROOT, metavar="DIR")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if arguments.draft != bool(arguments.register):
        parser.error("--draft and --register PATH go together")
    try:
        problems = _problems(
            arguments.root.resolve(), flavours[arguments.flavour],
            arguments.file, arguments.register,
        )
    except common.UsageError as error:
        print(f"rules_lint: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"rules_lint: {error}", file=sys.stderr)
        return EXIT_CANNOT
    report = {"passed": not problems, "problems": problems}
    sys.stdout.write(common.render(report))
    return EXIT_FAILED if problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
