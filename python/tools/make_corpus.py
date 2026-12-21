#!/usr/bin/env python3
# python-kind: script
"""Record what each file of the corpus is expected to break (A-2).

Usage:
    python3.12 -B -m tools.make_corpus [--check]

The corpus is in `corpus/`: good files, near-misses, a failing file for
each rule, poor files and legacy-style files. The tool runs the checker
on every file and writes `corpus/expected.json` and the manifest.
With `--check` it writes nothing and compares instead.

The target of a failing file, and the rule that a near-miss guards, are
in the name of the file, so a person writes them and the tool never
guesses.

Exit codes:
    0  the record was written, or it is up to date.
    1  a failing file does not break its rule, a good file or a
       near-miss breaks one, or the record is out of date.
"""

import argparse
import json
from pathlib import Path
import re
import sys

from pythoncheck import catalogue, deadline, sources
from pythoncheck.orchestrator import Orchestrator
from pythoncheck.rules import registry

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
EXPECTED = CORPUS / "expected.json"
MANIFEST = CORPUS / "manifest.md"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_WRONG = 1
NEWLINE = "\n"
BLANK = " "
EMPTY = ""
PIPE = "|"
TARGET_FIELD = "target"
BREAKS_FIELD = "breaks"
CONFORMING = ("good", "near-miss")
BROKEN = ("poor", "legacy")
FAILURES = "failures"
SETS = ("good", "near-miss", "failures", "poor", "legacy")
TARGET = re.compile(r"^(?:test_)?(?:f|near)_([a-z]+)_(\d{3})_")
NAME_FOLDER = re.compile(r"^f_([a-z]+)_(\d{3})$")
PREFIX = "PYT-"


def files_of(folder: str) -> list[str]:
    """List the Python files of one set, relative to the corpus.

    Args:
        folder: The name of the set.

    Returns:
        The paths with `/`, in order.
    """
    base = CORPUS / folder
    return [path.relative_to(CORPUS).as_posix()
            for path in sorted(base.rglob("*.py"))]


def target_of(path: str) -> str | None:
    """Read the rule that a file is named for.

    Args:
        path: The path of the file, relative to the corpus.

    Returns:
        The rule identifier, or None when the name holds none.
    """
    parts = Path(path).parts
    found = TARGET.match(parts[-1])
    if found is None:
        found = NAME_FOLDER.match(Path(path).parent.name)
    if found is None:
        return None
    return f"{PREFIX}{found.group(1).upper()}-{found.group(2)}"


def run_checker(paths: list[str]) -> dict[str, list[str]]:
    """Check files with every rule.

    Args:
        paths: The paths of the files, relative to the corpus.

    Returns:
        The sorted rules that each file breaks.
    """
    data = catalogue.Catalogue.load()
    orchestrator = Orchestrator(
        data, registry.all_rules(), deadline.factory()
    )
    results = orchestrator.check(sources.load(CORPUS, paths))
    return {
        result.path: sorted({report.rule for report in result.reports})
        for result in results
    }


def build() -> dict[str, dict[str, object]]:
    """Run the checker on the whole corpus and describe each file.

    Returns:
        For each set, for each file: the rules that it breaks and the
        rule that its name gives.
    """
    record: dict[str, dict[str, object]] = {}
    for name in SETS:
        paths = files_of(name)
        broken = run_checker(paths)
        record[name] = {
            path: {TARGET_FIELD: target_of(path), BREAKS_FIELD: broken[path]}
            for path in paths
        }
    return record


def fault(name: str, path: str, item: dict[str, object]) -> str:
    """Say what is wrong with one file of a record.

    Args:
        name: The set that the file is in.
        path: The path of the file.
        item: The target and the broken rules of the file.

    Returns:
        A sentence, or an empty string when the file is as it should be.
    """
    breaks = item[BREAKS_FIELD]
    if name in CONFORMING and breaks:
        return f"{path} should conform and breaks {breaks}"
    if name == FAILURES and item[TARGET_FIELD] not in breaks:
        return f"{path} does not break {item[TARGET_FIELD]}"
    if name in BROKEN and not breaks:
        return f"{path} breaks no rule"
    return ""


def problems(record: dict[str, dict[str, object]]) -> list[str]:
    """Find what is wrong with a record.

    Args:
        record: The result of `build`.

    Returns:
        A sentence for each fault.
    """
    found: list[str] = []
    for name in SETS:
        sentences = (fault(name, path, item)
                     for path, item in record[name].items())
        found.extend(filter(None, sentences))
    return found


def manifest(record: dict[str, dict[str, object]]) -> str:
    """Write the manifest of the corpus as text.

    Args:
        record: The result of `build`.

    Returns:
        The text of `manifest.md`.
    """
    lines = [
        "# Corpus manifest",
        "",
        "Written by `python3.12 -B -m tools.make_corpus`. Do not edit.",
        "",
    ]
    for name in SETS:
        lines += [f"## {name}", "", "| File | Target | Breaks |",
                  "| --- | --- | --- |"]
        for path, item in record[name].items():
            rules = item[BREAKS_FIELD]
            breaks = ", ".join(rule[len(PREFIX):] for rule in rules)
            target = (item[TARGET_FIELD] or "")[len(PREFIX):]
            cells = [f"`{path}`", target, breaks]
            padded = [
                f"{BLANK}{cell}{BLANK}" if cell else BLANK for cell in cells
            ]
            lines.append(PIPE + PIPE.join(padded) + PIPE)
        lines.append(EMPTY)
    return NEWLINE.join(lines[:-1])


def main() -> int:
    """Write the record, or check it.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="make_corpus")
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args()
    record = build()
    wrong = problems(record)
    if wrong:
        print(NEWLINE.join(wrong))
        return EXIT_WRONG
    text = json.dumps(record, indent=1, sort_keys=True) + NEWLINE
    if arguments.check:
        current = EXPECTED.read_text(encoding=ENCODING)
        return EXIT_OK if current == text else EXIT_WRONG
    EXPECTED.write_text(text, encoding=ENCODING)
    MANIFEST.write_text(manifest(record) + NEWLINE, encoding=ENCODING)
    print(f"{sum(len(item) for item in record.values())} files recorded")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
