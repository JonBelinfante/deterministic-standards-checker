#!/usr/bin/env python3
# python-kind: script
"""Record what each file of the corpus gives (A-2, corpus plan 3).

`corpus/intent.json` is written by hand and says what each file is meant
to do. This tool runs the checker on every file it lists and writes
`corpus/expected.json`, the record of what each file gives: the rules it
breaks and the position of every finding. It never edits the intent or a
corpus file.

Usage:
    python3.12 -B -m tools.make_corpus [--check]

With `--check` nothing is written, and the record on disk is compared
with what the checker gives now.

Run from java/. `make py-bytes` writes the files of
`corpus/bytes.json` first.

Exit codes:
    0  the record was written, or it is up to date.
    1  a file does not do what its intent says, the files and the intent
       do not match, or with `--check` the record is out of date. With a
       conflict nothing is written.
    2  the intent, a file or the checker could not be read.
"""

__all__ = [
    "BREAKS",
    "BROKEN",
    "CONFORMING",
    "CORPUS",
    "ENCODING",
    "EXIT_OK",
    "EXIT_UNREADABLE",
    "EXIT_WRONG",
    "EXPECTED",
    "FINDINGS",
    "INTENT",
    "NEWLINE",
    "PATH",
    "ROOT",
    "SET",
    "SETS",
    "SUFFIX",
    "build",
    "compare",
    "fault",
    "files_on_disk",
    "form_fault",
    "is_rules",
    "listing_faults",
    "main",
    "problems",
    "read_intent",
    "render",
    "rules_of",
    "run",
    "run_checker",
]

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import sys

from javacheck import catalogue, deadline, sources
from javacheck.exits import DidNotRunError
from javacheck.orchestrator import Orchestrator
from javacheck.rules import registry

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
INTENT = CORPUS / "intent.json"
EXPECTED = CORPUS / "expected.json"
ENCODING = "utf-8"
SUFFIX = ".java"
PATH = "path"
SET = "set"
BREAKS = "breaks"
FINDINGS = "findings"
NEWLINE = "\n"
EXIT_OK = 0
EXIT_WRONG = 1
EXIT_UNREADABLE = 2
CONFORMING = ("good", "near-miss")
BROKEN = ("failures", "poor", "legacy")
SETS = ("good", "near-miss", "failures", "poor", "legacy")

type Entry = dict[str, object]
type Record = dict[str, dict[str, object]]


def read_intent(path: Path = INTENT) -> list[Entry]:
    """Read the entries of the intent file.

    Args:
        path: The intent file.

    Returns:
        The entries, in the order of the file.

    Raises:
        OSError: The file cannot be read.
        ValueError: The file is not valid JSON in UTF-8, or an entry is
            not in the form of the corpus plan, section 3.
    """
    try:
        data = json.loads(path.read_bytes().decode(ENCODING))
    except (ValueError, RecursionError) as error:
        raise ValueError("the intent is not valid JSON in UTF-8") from error
    files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(files, list):
        raise ValueError("the intent has no list of files")
    for entry in files:
        form_fault(entry)
    return files


def form_fault(entry: object) -> None:
    """Refuse an entry that cannot be used.

    Args:
        entry: One item of the list of files.

    Raises:
        ValueError: The entry has no text path, is in no known set, or
            lists its broken rules wrongly. The message names the path
            when there is one.
    """
    if not isinstance(entry, dict) or not isinstance(entry.get(PATH), str):
        raise ValueError("an entry of the intent has no path")
    path = entry[PATH]
    if entry.get(SET) not in SETS:
        raise ValueError(f"{path}: the set is not one of the five")
    breaks = entry.get(BREAKS)
    if entry[SET] in BROKEN and not is_rules(breaks):
        raise ValueError(f"{path}: breaks is not a list of rules")
    if entry[SET] in CONFORMING and breaks is not None:
        raise ValueError(f"{path}: a conforming file lists no breaks")


def is_rules(value: object) -> bool:
    """Say whether a value is a list of text.

    Args:
        value: The value.

    Returns:
        True when it is a list whose items are all text.
    """
    return isinstance(value, list) and all(
        isinstance(item, str) for item in value
    )


def files_on_disk() -> list[str]:
    """List every Java file under the corpus.

    Returns:
        The paths relative to the corpus, with `/`, in byte order.
    """
    found = (
        path.relative_to(CORPUS).as_posix()
        for path in CORPUS.rglob(f"*{SUFFIX}")
    )
    return sorted(found, key=lambda name: name.encode(ENCODING))


def run_checker(paths: Sequence[str]) -> dict[str, list[str]]:
    """Check files with every rule.

    Args:
        paths: The paths of the files, relative to the corpus.

    Returns:
        For each path, a line of text for each finding, as
        `RULE line:column`, in the order of line, column and rule.

    Raises:
        InputError: A file cannot be read.
        DidNotRunError: The checker did not run on a file.
    """
    data = catalogue.Catalogue.load()
    factory = deadline.factory()
    orchestrator = Orchestrator(data, registry.all_rules(), factory)
    results = orchestrator.check(sources.load(CORPUS, list(paths), factory))
    return {
        result.path: [
            f"{report.rule} {report.line}:{report.column}"
            for report in sorted(
                result.reports,
                key=lambda item: (item.line, item.column, item.rule),
            )
        ]
        for result in results
    }


def rules_of(findings: Sequence[str]) -> list[str]:
    """Name the rules in some findings.

    Args:
        findings: Lines of text, each beginning with a rule.

    Returns:
        The rules, each once, in order.
    """
    return sorted({line.split(" ")[0] for line in findings})


def build(entries: Sequence[Entry]) -> Record:
    """Run the checker on every file of the intent.

    Args:
        entries: The entries of the intent.

    Returns:
        For each path, in order: its set, the rules it breaks and the
        position of each finding.

    Raises:
        InputError: A file cannot be read.
        DidNotRunError: The checker did not run on a file.
    """
    paths = [str(entry[PATH]) for entry in entries]
    found = run_checker(paths)
    return {
        str(entry[PATH]): {
            SET: entry[SET],
            BREAKS: rules_of(found[str(entry[PATH])]),
            FINDINGS: found[str(entry[PATH])],
        }
        for entry in sorted(entries, key=lambda item: str(item[PATH]))
    }


def fault(entry: Entry, item: dict[str, object]) -> str:
    """Say what is wrong with one file.

    Args:
        entry: The entry of the intent.
        item: What the checker gave for the file.

    Returns:
        A sentence, or an empty string when the file does what it is
        meant to.
    """
    path = entry[PATH]
    breaks = item[BREAKS]
    if not str(path).startswith(f"{entry[SET]}/"):
        return f"{path} is not in the folder of its set"
    if entry[SET] in CONFORMING:
        return f"{path} should conform and breaks {breaks}" if breaks else ""
    meant = sorted(set(entry[BREAKS]))
    if breaks != meant:
        return f"{path} should break {meant}, not {breaks}"
    return ""


def listing_faults(
    entries: Sequence[Entry], on_disk: Sequence[str]
) -> list[str]:
    """Find where the intent and the files on disk do not match.

    Args:
        entries: The entries of the intent.
        on_disk: The Java files under the corpus.

    Returns:
        A sentence for each path listed twice, left out of the intent or
        listed and not a file.
    """
    paths = [str(entry[PATH]) for entry in entries]
    found = [
        f"{path} is listed more than once"
        for path in sorted(set(paths))
        if paths.count(path) > 1
    ]
    found += [
        f"{path} is not in the intent"
        for path in sorted(set(on_disk) - set(paths))
    ]
    found += [
        f"{path} is listed and is not a file"
        for path in sorted(set(paths) - set(on_disk))
    ]
    return found


def problems(
    entries: Sequence[Entry], record: Record, on_disk: Sequence[str]
) -> list[str]:
    """Find every conflict of the intent, the files and the checker.

    Args:
        entries: The entries of the intent.
        record: The result of `build`.
        on_disk: The Java files under the corpus.

    Returns:
        A sentence for each fault, the listing first, then each file in
        order of path.
    """
    ordered = sorted(entries, key=lambda entry: str(entry[PATH]))
    sentences = (
        fault(entry, record[str(entry[PATH])])
        for entry in ordered
        if str(entry[PATH]) in record
    )
    return listing_faults(entries, on_disk) + [
        sentence for sentence in sentences if sentence
    ]


def render(record: Record) -> str:
    """Write the record as text.

    Args:
        record: The result of `build`.

    Returns:
        The text of `expected.json`, ending with one line feed.
    """
    return json.dumps(record, indent=2, sort_keys=True) + NEWLINE


def compare(text: str, path: Path = EXPECTED) -> int:
    """Compare the record on disk with the one just built.

    Args:
        text: The record as the tool writes it.
        path: The record on disk.

    Returns:
        The exit code. A difference is named on standard error.
    """
    if not path.is_file():
        print("make_corpus: expected.json is missing", file=sys.stderr)
        return EXIT_WRONG
    if path.read_bytes().decode(ENCODING) != text:
        print(
            "make_corpus: expected.json is out of date; run make py-corpus",
            file=sys.stderr,
        )
        return EXIT_WRONG
    return EXIT_OK


def run(check: bool) -> int:
    """Run the checker on the corpus and write or compare the record.

    Args:
        check: True to write nothing and compare instead.

    Returns:
        The exit code.

    Raises:
        OSError: A file cannot be read or written.
        ValueError: The intent cannot be used.
        InputError: A file of the corpus cannot be read.
        DidNotRunError: The checker did not run on a file.
    """
    entries = read_intent(INTENT)
    record = build(entries)
    wrong = problems(entries, record, files_on_disk())
    if wrong:
        print(NEWLINE.join(wrong), file=sys.stderr)
        return EXIT_WRONG
    text = render(record)
    if check:
        return compare(text, EXPECTED)
    EXPECTED.write_bytes(text.encode(ENCODING))
    print(f"{len(record)} files recorded")
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Write the record, or check it.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="make_corpus")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run(args.check)
    except (OSError, ValueError, sources.InputError, DidNotRunError) as error:
        print(f"make_corpus: {error}", file=sys.stderr)
        return EXIT_UNREADABLE


if __name__ == "__main__":
    sys.exit(main())
