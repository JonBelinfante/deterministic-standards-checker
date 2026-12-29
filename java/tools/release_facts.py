# python-kind: library
"""What the release record states about the project.

The decision notes added since the previous release, the number of
clauses, rules and tests, and the tag of the previous release. The
tools `bump_version` and `release` read them; nothing here writes.
"""

__all__ = [
    "DECISIONS",
    "GOLDEN",
    "RULES_FILE",
    "TAG_PREFIX",
    "clause_count",
    "count_tests",
    "decisions_since",
    "facts",
    "previous_tag",
]

import json
from pathlib import Path
import unittest

from tools.release_common import ENCODING, NEWLINE, git, read

RULES_FILE = "javacheck/data/rules.json"
GOLDEN = "testdata/golden"
DECISIONS = "docs/decisions"
TAG_PREFIX = "java-v"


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
