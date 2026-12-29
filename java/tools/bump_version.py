#!/usr/bin/env python3
# python-kind: script
"""Raise the Java checker's version where it is written.

Usage:
    python3.12 -B -m tools.bump_version --version X.Y.Z [--date DATE]
    python3.12 -B -m tools.bump_version --version X.Y.Z --dry-run
    python3.12 -B -m tools.bump_version --check
    python3.12 -B -m tools.bump_version --version X.Y.Z --first

The tool raises the version in every place that states it, rolls the
CHANGELOG and writes the release record in docs/releases. With `--first`
it dates the CHANGELOG heading of a first release and keeps the version.
Run it from `java/` on a clean tree. Nothing is written unless every
place matches as expected. The tool never commits and never tags.

Exit codes:
    0  the change was made, or every place states the version.
    1  something is wrong and nothing was written.
    2  a usage error.
"""

__all__ = [
    "CHANGELOG",
    "DECISIONS",
    "EXIT_OK",
    "EXIT_PROBLEM",
    "GOLDEN",
    "IN_PACKAGE",
    "IN_PLUGIN",
    "IN_SNAPSHOT",
    "PLACES",
    "RELEASES",
    "RULES_FILE",
    "STORE",
    "TAG_PREFIX",
    "THIS",
    "THREE_NUMBERS",
    "VERSION_FILE",
    "as_tuple",
    "check",
    "clause_count",
    "clean_tree",
    "count_tests",
    "current_version",
    "decisions_since",
    "facts",
    "main",
    "parse",
    "place_problems",
    "plan",
    "planned_changes",
    "previous_tag",
    "replacements",
    "report_check",
    "rewrite",
    "validate",
    "validate_order",
    "write_all",
]

import argparse
import datetime
import json
from pathlib import Path
import re
import sys
import unittest

from tools import release_text
from tools.release_common import (
    ENCODING,
    NEWLINE,
    ROOT,
    ReleaseError,
    git,
    read,
)

STORE = "store_true"
EXIT_OK = 0
EXIT_PROBLEM = 1
THIS = re.compile(r'__version__ = "(\d+\.\d+\.\d+)"')
VERSION_FILE = "javacheck/version.py"
RULES_FILE = "javacheck/data/rules.json"
GOLDEN = "testdata/golden"
RELEASES = "docs/releases"
DECISIONS = "docs/decisions"
TAG_PREFIX = "java-v"
CHANGELOG = release_text.CHANGELOG
THREE_NUMBERS = re.compile(r"\d+\.\d+\.\d+")

IN_PACKAGE = re.compile(
    r"""
    (?P<head>__version__\ =\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""",
    re.VERBOSE,
)
IN_PLUGIN = re.compile(
    r"""
    (?P<head>"version":\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""",
    re.VERBOSE,
)
IN_SNAPSHOT = re.compile(
    r"""
    (?P<head>"checkerVersion":\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""",
    re.VERBOSE,
)

# Every place that states the current version: the file, a pattern whose
# group `version` is the version, and how many matches there must be.
PLACES: tuple[tuple[str, re.Pattern[str], int], ...] = (
    (VERSION_FILE, IN_PACKAGE, 1),
    ("plugin/.claude-plugin/plugin.json", IN_PLUGIN, 1),
    ("testdata/comfort/expected.json", IN_SNAPSHOT, 1),
)


def rewrite(text: str, pattern: re.Pattern[str], new: str) -> str:
    """Put a new version into every match of a pattern.

    Args:
        text: The text of the file.
        pattern: A pattern with the groups head, version and tail.
        new: The version.

    Returns:
        The new text.
    """
    return pattern.sub(lambda found: found["head"] + new + found["tail"], text)


def as_tuple(version: str) -> tuple[int, ...]:
    """Split a version into numbers, so that versions can be compared.

    Args:
        version: Three numbers with dots between them.

    Returns:
        The numbers.
    """
    return tuple(int(part) for part in version.split("."))


def current_version(root: Path) -> str:
    """Read the version that the package states.

    Args:
        root: The project folder.

    Returns:
        The version.

    Raises:
        ReleaseError: The file states no release version.
    """
    match = THIS.search(read(root, VERSION_FILE))
    if match is None:
        message = f"{VERSION_FILE} has no release version"
        raise ReleaseError(message)
    return match.group(1)


def place_problems(root: Path, current: str) -> list[str]:
    """Find the places that do not state the current version.

    Args:
        root: The project folder.
        current: The version that every place must state.

    Returns:
        A sentence for each fault.
    """
    problems: list[str] = []
    for relative, pattern, count in PLACES:
        found = [
            item["version"] for item in pattern.finditer(read(root, relative))
        ]
        if len(found) != count:
            problems.append(
                f"{relative}: expected {count} match(es), "
                f"found {len(found)}"
            )
        problems.extend(
            f"{relative}: says {version}, not {current}"
            for version in found
            if version != current
        )
    return problems


def check(root: Path = ROOT) -> list[str]:
    """Find every place that does not state the current version.

    Args:
        root: The project folder.

    Returns:
        A sentence for each fault, and one for a missing heading.
    """
    current = current_version(root)
    problems = place_problems(root, current)
    lines = read(root, CHANGELOG).split(NEWLINE)
    if not release_text.has_heading(lines, current):
        problems.append(f"{CHANGELOG}: no heading for {current}")
    return problems


def decisions_since(root: Path, tag: str) -> list[tuple[str, str]]:
    """Find the decision notes added since the previous release.

    Args:
        root: The project folder.
        tag: The tag of the previous release, or an empty string.

    Returns:
        The file name and the title of each note.
    """
    if not tag:
        return []
    added = git(
        root,
        "diff",
        "--name-only",
        "--diff-filter=A",
        f"{tag}..HEAD",
        "--",
        str(root / DECISIONS),
    ).stdout.split()
    top = Path(git(root, "rev-parse", "--show-toplevel").stdout.strip())
    found = []
    for relative in sorted(added):
        first = (
            (top / relative).read_text(encoding=ENCODING).split(NEWLINE, 1)[0]
        )
        found.append((Path(relative).name, first.lstrip("# ").strip()))
    return found


def clause_count(path: Path) -> int:
    """Count the clauses that a manifest lists.

    Args:
        path: The manifest.

    Returns:
        The number of lines that are not blank.
    """
    lines = path.read_text(encoding=ENCODING).splitlines()
    return sum(1 for line in lines if line.strip())


def facts(root: Path) -> dict[str, int]:
    """Count what the release record states.

    Args:
        root: The project folder.

    Returns:
        The standard version, the constitution version, and the numbers
        of rules and clauses.
    """
    data = json.loads(read(root, RULES_FILE))
    manifests = (root / GOLDEN).glob("*/clauses.txt")
    clauses = sum(clause_count(path) for path in manifests)
    return {
        "standard": data["standard"]["version"],
        "constitution": data["constitutionVersion"],
        "rules": len(data["rules"]),
        "clauses": clauses,
    }


def count_tests(root: Path) -> int:
    """Count the tests of the project.

    Args:
        root: The project folder.

    Returns:
        The number of test cases.
    """
    loader = unittest.defaultTestLoader
    suite = loader.discover(str(root / "tests"), top_level_dir=str(root))
    return suite.countTestCases()


def previous_tag(root: Path) -> str:
    """Find the tag of the previous release.

    Args:
        root: The project folder.

    Returns:
        The tag, or an empty string when there is none.
    """
    done = git(
        root, "describe", "--tags", "--abbrev=0", "--match", TAG_PREFIX + "*"
    )
    return done.stdout.strip() if done.returncode == 0 else ""


def validate_order(new: str, current: str, tag: str, *, first: bool) -> None:
    """Refuse a version that is not in the right order.

    Args:
        new: The version asked for.
        current: The version in the package.
        tag: The previous tag, or an empty string.
        first: Whether this is the first release.

    Raises:
        ReleaseError: The order is wrong.
    """
    if first and (new != current or tag):
        message = (
            f"--first is for the first release: the version must "
            f"be the current {current}, and no earlier release "
            f"may exist (found {tag or 'none'})"
        )
        raise ReleaseError(message)
    if not first and as_tuple(new) <= as_tuple(current):
        message = f"{new} is not higher than the current version {current}"
        raise ReleaseError(message)


def validate(root: Path, new: str, tag: str, *, first: bool) -> None:
    """Refuse a bump that cannot be made.

    Args:
        root: The project folder.
        new: The version asked for.
        tag: The previous tag, or an empty string.
        first: Whether this is the first release.

    Raises:
        ReleaseError: The version is not three numbers, is out of
            order, or
            the places that state it disagree.
    """
    if not THREE_NUMBERS.fullmatch(new):
        message = f"the version must be three numbers, got: {new}"
        raise ReleaseError(message)
    validate_order(new, current_version(root), tag, first=first)
    problems = check(root)
    if problems:
        listing = "\n  ".join(problems)
        message = f"the places that state the version disagree:\n  {listing}"
        raise ReleaseError(message)


def replacements(
    root: Path, new: str, iso: str, *, first: bool
) -> tuple[dict[str, str], str]:
    """Work out the new text of every file that the bump changes.

    Args:
        root: The project folder.
        new: The version.
        iso: The date as `YYYY-MM-DD`.
        first: Whether this is the first release.

    Returns:
        The new text of each file, and the text released.
    """
    changes: dict[str, str] = {}
    if first:
        text = read(root, CHANGELOG)
        changelog, body = release_text.date_first_heading(text, new, iso)
        return {CHANGELOG: changelog}, body
    for relative, pattern, _ in PLACES:
        changes[relative] = rewrite(read(root, relative), pattern, new)
    text = read(root, CHANGELOG)
    changes[CHANGELOG], body = release_text.roll_changelog(text, new, iso)
    return changes, body


def plan(
    root: Path,
    new: str,
    iso: str,
    tests: int,
    tag: str,
    *,
    first: bool = False,
) -> dict[str, str]:
    """Work out every change, and refuse if anything is not as expected.

    Args:
        root: The project folder.
        new: The version.
        iso: The date as `YYYY-MM-DD`.
        tests: The number of tests, for the record.
        tag: The previous tag, or an empty string.
        first: Whether this is the first release.

    Returns:
        The new text of every file, by path.

    Raises:
        ReleaseError: The record already exists, or a check failed.
    """
    validate(root, new, tag, first=first)
    changes, body = replacements(root, new, iso, first=first)
    path = f"{RELEASES}/{new}.md"
    if (root / path).exists():
        message = f"{path} already exists"
        raise ReleaseError(message)
    numbers = {**facts(root), "tests": tests}
    stated = release_text.Release(
        new, iso, tag, body, numbers, decisions_since(root, tag)
    )
    changes[path] = release_text.record(stated)
    return changes


def write_all(root: Path, changes: dict[str, str]) -> None:
    """Write every file or none of them.

    Each file goes to a temporary name first. They are renamed
    into place only when all of them are written.

    Args:
        root: The project folder.
        changes: The new text of each file, by path.

    Raises:
        OSError: A file could not be written. None is changed.
    """
    written: list[Path] = []
    try:
        for relative, text in changes.items():
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + ".bump")
            temporary.write_text(text, encoding=ENCODING, newline=NEWLINE)
            written.append(temporary)
    except OSError:
        for temporary in written:
            temporary.unlink()
        raise
    for temporary in written:
        temporary.replace(temporary.with_name(temporary.name[:-5]))


def clean_tree(root: Path) -> bool:
    """Say whether the working tree has no change.

    Args:
        root: The project folder.

    Returns:
        True when git reports nothing for the folder.
    """
    done = git(root, "status", "--porcelain", "--", ".")
    return done.returncode == 0 and not done.stdout.strip()


def report_check(root: Path) -> int:
    """Say whether every place states the current version.

    Args:
        root: The project folder.

    Returns:
        The exit code.
    """
    problems = check(root)
    print(
        NEWLINE.join(problems)
        if problems
        else f"every place states {current_version(root)}"
    )
    return EXIT_PROBLEM if problems else EXIT_OK


def planned_changes(
    arguments: argparse.Namespace, root: Path
) -> dict[str, str]:
    """Work out the changes that the arguments ask for.

    Args:
        arguments: The command line.
        root: The project folder.

    Returns:
        The new text of every file, by path.

    Raises:
        ReleaseError: There is no version, or the tree is not clean.
    """
    if not arguments.version:
        message = "--version is required (or --check)"
        raise ReleaseError(message)
    if not arguments.dry_run and not clean_tree(root):
        message = "the working tree is not clean: commit or stash first"
        raise ReleaseError(message)
    return plan(
        root,
        arguments.version,
        arguments.date,
        count_tests(root),
        previous_tag(root),
        first=arguments.first,
    )


def parse(argv: list[str]) -> argparse.Namespace:
    """Read the command line.

    Args:
        argv: The arguments.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(prog="bump_version")
    parser.add_argument("--version")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--dry-run", action=STORE)
    parser.add_argument("--check", action=STORE)
    parser.add_argument("--first", action=STORE)
    return parser.parse_args(argv)


def main() -> int:
    """Make the change, show it, or check the places.

    Returns:
        The exit code.
    """
    arguments = parse(sys.argv[1:])
    try:
        if arguments.check:
            return report_check(ROOT)
        changes = planned_changes(arguments, ROOT)
        if not arguments.dry_run:
            write_all(ROOT, changes)
    except (ReleaseError, OSError) as error:
        print(f"bump_version: {error}", file=sys.stderr)
        return EXIT_PROBLEM
    verb = "would change " if arguments.dry_run else "changed "
    print(NEWLINE.join(verb + relative for relative in sorted(changes)))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
