#!/usr/bin/env python3
# python-kind: script
"""Check a flavour's corpus files against its intent file.

Usage:
    corpus_lint FLAVOUR

Run it as `python3 -B -m tools.agent_tools.corpus_lint`. The intent file
is corpus/intent.json in the flavour's folder. It holds an object whose
`files` is a list with one entry for each corpus file: its `path` inside
corpus/, its `set` and, for a failing or near-miss file, the full `rule`
it breaks or guards. An entry with `"declares_kind": false` is exempt from
the kind-line check; every other file needs the line. The checker is not run.

Exit codes:
    0  the corpus and its intent file agree.
    1  there are problems, listed in the output.
    2  an unknown flavour, or a file that cannot be read.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Sequence
import json
from pathlib import Path
import sys

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_PROBLEMS = 1
EXIT_USAGE = 2
CORPUS = "corpus"
INTENT = "intent.json"
FAILURES = "failures"
NEEDS_RULE = (FAILURES, "near-miss")
SETS = ("good", "legacy", "poor", *NEEDS_RULE)
# A declaration is the first line, or the second after a shebang.
DECLARED_WITHIN = 2
SET = "set"
PATH = "path"
RULE = "rule"
DECLARES_KIND = "declares_kind"


def _json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding=ENCODING))
    except (OSError, ValueError) as error:
        message = f"cannot read {path.name}: {error}"
        raise common.UsageError(message) from error


def _entries(corpus: Path) -> list[dict[str, str]]:
    data = _json(corpus / INTENT)
    found = data.get("files") if isinstance(data, dict) else None
    listed = isinstance(found, list) and all(
        isinstance(entry, dict) for entry in found
    )
    if not listed:
        message = f"{INTENT} must hold an object with a list `files`"
        raise common.UsageError(message)
    return found


def _on_disk(corpus: Path, suffix: str) -> set[str]:
    return {
        path.relative_to(corpus).as_posix()
        for path in corpus.rglob(f"*{suffix}")
        if path.is_file()
    }


def _listing(named: list[str], present: set[str]) -> Iterator[str]:
    for name in sorted(present - set(named)):
        yield f"{name}: not in {INTENT}"
    for name in sorted(set(named)):
        if name not in present:
            yield f"{name}: in {INTENT}, but there is no such file"
        if named.count(name) > 1:
            yield f"{name}: in {INTENT} {named.count(name)} times"


def _entry(entry: dict[str, str], approved: set[str]) -> Iterator[str]:
    name, kind = entry.get(PATH, "an entry with no path"), entry.get(SET)
    if kind not in SETS:
        yield f"{name}: the set {kind!r} is not one of {', '.join(SETS)}"
    elif kind in NEEDS_RULE and entry.get(RULE) not in approved:
        yield (f"{name}: a {kind} entry names a rule in "
               f"rules-approved.json, and {entry.get(RULE)!r} is not one")


def _exempt(entries: list[dict[str, str]]) -> set[str]:
    # Only an explicit `false` exempts a file from the kind line.
    return {
        str(entry.get(PATH, ""))
        for entry in entries
        if entry.get(DECLARES_KIND, True) is False
    }


def _declarations(
    corpus: Path, present: set[str], pattern: str, exempt: set[str]
) -> Iterator[str]:
    if not pattern:
        return
    for name in sorted(present - exempt):
        data = (corpus / name).read_bytes()
        lines = data.splitlines()[:DECLARED_WITHIN]
        if not any(line.startswith(pattern.encode()) for line in lines):
            yield f"{name}: no `{pattern}` line at the top"


def _uncovered(
    entries: list[dict[str, str]], approved: set[str]
) -> Iterator[str]:
    broken = {
        entry.get(RULE) for entry in entries if entry.get(SET) == FAILURES
    }
    for rule in sorted(approved - broken):
        yield f"{rule}: no failing file breaks this rule"


def _problems(flavour: common.Flavour) -> list[str]:
    folder = ROOT / flavour.folder
    corpus = folder / CORPUS
    entries = _entries(corpus)
    rules = _json(folder / "docs" / "rules-approved.json")
    approved = {row["id"] for row in rules["rules"]}
    present = _on_disk(corpus, flavour.suffix)
    named = [str(entry.get(PATH, "")) for entry in entries]
    found = list(_listing(named, present))
    for entry in entries:
        found += _entry(entry, approved)
    found += _declarations(
        corpus, present, flavour.kind, _exempt(entries)
    )
    return found + list(_uncovered(entries, approved))


def main(argv: Sequence[str] | None = None) -> int:
    """Check one flavour's corpus.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="corpus_lint", description="Check a corpus against its intent."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        problems = _problems(flavours[arguments.flavour])
    except common.UsageError as error:
        print(f"corpus_lint: {error}", file=sys.stderr)
        return EXIT_USAGE
    report = {"passed": not problems, "problems": problems}
    sys.stdout.write(common.render(report))
    return EXIT_PROBLEMS if problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
