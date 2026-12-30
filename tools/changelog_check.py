#!/usr/bin/env python3
# python-kind: script
"""Fail when a golden result changes and its changelog does not (AC18).

Usage:
    python3 tools/changelog_check.py [--base origin/main]

A pull request that changes a file under a flavour's
`testdata/golden/` must also change that flavour's `CHANGELOG.md`. The
tool compares the files changed between the base and the current
commit (`git diff --name-only BASE...HEAD`). Each flavour has its own
changelog: bash/, docker-compose/, docker/, java/, markdown/ and python/. A
change that only touches a changelog, or none of the golden folders,
passes. It uses the standard library only.

Exit codes:
    0  every golden change has its changelog entry.
    1  a changelog is missing.
    2  git failed.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import subprocess
import sys

FLAVOURS = ("bash", "docker-compose", "docker", "java", "markdown", "python")
GIT_SECONDS = 120
EXIT_OK = 0
EXIT_MISSING = 1
EXIT_GIT = 2
NAME = "changelog_check"


def problems(changed: list[str]) -> list[str]:
    """Find each flavour whose golden results changed without its log.

    Args:
        changed: The paths that the change touches.

    Returns:
        One message for each flavour whose golden results changed and
        whose `CHANGELOG.md` did not.
    """
    found = []
    for flavour in FLAVOURS:
        prefix = f"{flavour}/testdata/golden/"
        golden = [name for name in changed if name.startswith(prefix)]
        if golden and f"{flavour}/CHANGELOG.md" not in changed:
            found.append(
                f"{flavour}: {len(golden)} golden file(s) changed "
                f"(first: {golden[0]}) but {flavour}/CHANGELOG.md did not"
            )
    return found


def changed_files(base: str) -> list[str]:
    """List the files that differ between the base and the commit.

    Args:
        base: The base to compare with.

    Returns:
        The paths.

    Raises:
        RuntimeError: Git failed.
    """
    done = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD"],
        capture_output=True, text=True, check=False, timeout=GIT_SECONDS,
    )
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or "git diff failed")
    return done.stdout.split()


def main(argv: Sequence[str] | None = None) -> int:
    """Check the change that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog=NAME, description="Check golden changes have a changelog."
    )
    parser.add_argument("--base", default="origin/main")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        changed = changed_files(args.base)
    except RuntimeError as error:
        print(f"{NAME}: {error}", file=sys.stderr)
        return EXIT_GIT
    found = problems(changed)
    for line in found:
        print(f"{NAME}: {line}")
    verdict = ("a changelog entry is missing" if found
               else "every golden change has its changelog entry")
    print(f"{NAME}: {len(changed)} changed file(s), {verdict}")
    return EXIT_MISSING if found else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
