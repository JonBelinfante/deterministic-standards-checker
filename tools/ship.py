#!/usr/bin/env python3
# python-kind: script
"""Commit, push, open a pull request, wait for its checks, and merge.

Usage:
    python3 tools/ship.py -m "Title" [--body TEXT] [--all] [--merge]

Run it on a feature branch, never on main. Without `--all` it commits
only what is already staged. With `--all` it stages every change first.
The commit and the pull request end with the attribution lines that the
project uses. An open pull request for the branch is reused. With
`--merge` it squash-merges and deletes the branch once every check has
passed, then returns to main and pulls. It needs git and gh, logged in.

Exit codes:
    0  done.
    1  a step failed.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import subprocess
import sys
import time

from tools.agent_tools import events

COMMIT_TRAILER = (
    "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
)
PR_TRAILER = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"
ROOT = Path(__file__).resolve().parent.parent
EXIT_OK = 0
EXIT_FAILED = 1
STEP_SECONDS = 3600
WATCH_SECONDS = 7200
MAIN_BRANCHES = ("main", "master")
GIT = "git"
GH = "gh"
PR = "pr"
CHECKS = "checks"
MAIN = "main"
QUIET = "-q"
BODY = "--body"
PASSING = {"pass", "skipping"}


def _note(**facts: object) -> None:
    # A record of an outward step, for the person who reads the log.
    events.log(ROOT, "ship", events.STEP, **facts)


class ShipError(Exception):
    """A step failed."""


def run(command: list[str], *, capture: bool = True,
        check: bool = True) -> str:
    """Run a command.

    Args:
        command: The command and its arguments.
        capture: Keep what it prints, and return it.
        check: Refuse when the command fails.

    Returns:
        What the command printed, without the end, when it is kept.

    Raises:
        ShipError: The command failed and `check` is set.
    """
    done = subprocess.run(command, capture_output=capture, text=True,
                          check=False, timeout=STEP_SECONDS)
    if check and done.returncode != 0:
        raise ShipError(
            f"{' '.join(command[:3])} failed:\n{done.stdout}{done.stderr}"
        )
    return done.stdout.strip() if capture else ""


def wait_for_checks(branch: str, attempts: int = 6,
                    pause: int = 10) -> subprocess.CompletedProcess[str]:
    """Watch the checks, retrying while GitHub shows none for the push.

    Args:
        branch: The pull request, or its branch.
        attempts: How many times to try.
        pause: The seconds to wait between tries.

    Returns:
        The result of the watch, once something was reported.

    Raises:
        ShipError: No check was reported.
    """
    for attempt in range(attempts):
        watched = subprocess.run(
            [GH, PR, CHECKS, branch, "--watch"], capture_output=True,
            text=True, check=False, timeout=WATCH_SECONDS,
        )
        if watched.stdout.strip():
            return watched
        if attempt < attempts - 1:
            time.sleep(pause)
    raise ShipError(
        "no checks were reported for the pull request: not merging"
    )


def check_state(branch: str) -> tuple[bool, str]:
    """Read the checks of a pull request.

    Every check must have passed or been skipped, and at least one must
    have passed. A skipped check (the `full` job on a pull request) does
    not block. A failed, cancelled or pending one does.

    Args:
        branch: The pull request, or its branch.

    Returns:
        Whether they passed, and a summary of the counts.
    """
    listing = run([GH, PR, CHECKS, branch, "--json", "name,bucket"],
                  check=False)
    counts: dict[str, int] = {}
    for row in json.loads(listing or "[]"):
        counts[row["bucket"]] = counts.get(row["bucket"], 0) + 1
    text = ", ".join(
        f"{number} {bucket}" for bucket, number in sorted(counts.items())
    ) or "no checks"
    return bool(counts.get("pass")) and set(counts) <= PASSING, text


def settled_state(branch: str, attempts: int = 6,
                  pause: int = 30) -> tuple[bool, str]:
    """Wait until the checks are finished and the list stops changing.

    A dependent job is registered only after the job it needs ends, so
    the watch can return before every check is listed. Two readings, a
    pause apart, must agree and hold nothing pending.

    Args:
        branch: The pull request, or its branch.
        attempts: How many times to watch.
        pause: The seconds between the two readings.

    Returns:
        Whether they passed, and a summary of the counts. They have not
        passed if they never settled.
    """
    text = ""
    for _ in range(attempts):
        wait_for_checks(branch)
        first = check_state(branch)
        time.sleep(pause)
        passed, text = check_state(branch)
        if first == (passed, text) and "pending" not in text:
            return passed, text
    return False, text


def commit_staged(title: str, branch: str, *, stage_all: bool) -> None:
    """Commit what is staged, or refuse when changes are not staged.

    Args:
        title: The commit title.
        branch: The current branch, for the message.
        stage_all: Stage every change first.

    Raises:
        ShipError: Changes exist and nothing is staged.
    """
    if stage_all:
        run([GIT, "add", "-A"])
    if run([GIT, "diff", "--cached", "--name-only"]):
        run([GIT, "commit", QUIET, "-m", f"{title}\n\n{COMMIT_TRAILER}"])
        print(f"committed on {branch}")
        _note(step="commit", branch=branch)
    elif run([GIT, "status", "--porcelain"]):
        raise ShipError(
            "nothing is staged but there are changes: stage them or use "
            "--all"
        )


def pull_request(branch: str, title: str, body: str) -> str:
    """Find the open pull request of the branch, or make one.

    Only an open pull request is reused. An earlier one for the same
    branch name may be closed, with its old checks.

    Args:
        branch: The branch.
        title: The title for a new pull request.
        body: The body for a new pull request.

    Returns:
        The address of the pull request.
    """
    listing = [GH, PR, "list", "--head", branch, "--state", "open",
               "--json", "url", "-q", ".[].url"]
    existing = run(listing, check=False)
    if existing:
        return existing.splitlines()[0]
    made = run([GH, PR, "create", "--base", MAIN, "--head", branch,
                "--title", title, BODY, f"{body}\n\n{PR_TRAILER}"])
    return made.splitlines()[-1]


def merge(address: str, title: str) -> None:
    """Squash-merge the pull request and bring main up to date.

    Args:
        address: The pull request.
        title: The title of the merge commit.
    """
    _note(step="merge", pull_request=address)
    run([GH, PR, "merge", address, "--squash", "--delete-branch",
         "--subject", title, BODY, COMMIT_TRAILER])
    run([GIT, "checkout", QUIET, MAIN])
    run([GIT, "pull", QUIET])
    print("merged; main is up to date: "
          + run([GIT, "log", "--oneline", "-1"]))


def ship(title: str, body: str, *, stage_all: bool,
         merge_it: bool) -> None:
    """Commit, push, open or reuse a pull request, wait, and merge.

    Args:
        title: The title of the commit and the pull request.
        body: The body of a new pull request.
        stage_all: Stage every change first.
        merge_it: Merge once every check has passed.

    Raises:
        ShipError: On a main branch, or a step failed.
    """
    branch = run([GIT, "rev-parse", "--abbrev-ref", "HEAD"])
    if branch in MAIN_BRANCHES:
        raise ShipError(f"on {branch}: make a branch first")
    commit_staged(title, branch, stage_all=stage_all)
    _note(step="push", branch=branch)
    run([GIT, "push", QUIET, "-u", "origin", branch])
    address = pull_request(branch, title, body)
    _note(step="pull request", pull_request=address)
    print(f"pull request: {address}")
    print("waiting for the checks")
    passed, text = settled_state(address)
    print(f"checks: {text}")
    _note(step="checks", passed=passed, pull_request=address)
    if not passed:
        raise ShipError("a check failed or did not finish: not merging")
    if merge_it:
        merge(address, title)


def main(argv: Sequence[str] | None = None) -> int:
    """Ship the work that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="ship", description="Commit, push, open a pull request."
    )
    parser.add_argument("-m", "--message", required=True)
    parser.add_argument(BODY, default="")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        ship(args.message, args.body, stage_all=args.all,
             merge_it=args.merge)
    except ShipError as problem:
        print(f"ship: {problem}", file=sys.stderr)
        return EXIT_FAILED
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
