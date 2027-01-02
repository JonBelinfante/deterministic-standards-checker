#!/usr/bin/env python3
# python-kind: script
"""Release one flavour from a clean main.

Usage:
    python3 tools/ship_release.py --flavour FLAVOUR --version X.Y.Z
        [--first] [--dry-run] [--no-install]

The flavour is bash, docker-compose, docker, java, markdown or python.
Run it from anywhere in the repository, on a clean `main` level with
origin/main. The steps each stop the whole run when they fail. Nothing
is tagged before the last two:

1. A branch `release/<tag>` and `make bump`. With `--first` it is the
   first release, which keeps the version.
2. tools/ship.py: commit, push, pull request, wait for its checks,
   squash-merge, back on main.
3. `make release TAG=<tag>`: every check, the whole gate, build, tag,
   push and the GitHub Release. It refuses before the tag if anything
   fails.
4. Wait for the release workflow, which rebuilds on a clean runner and
   compares the checksum.
5. `make plugin-install`, skipped with `--no-install`. Then run
   /reload-plugins in Claude Code.

`--dry-run` shows what the bump would change and stops: nothing is
written, pushed or merged. A release is made only when Jon asks
(docs/releasing.md). This tool is how, not whether. It needs git, gh
(logged in), make and python3.

Exit codes:
    0  the release was made, or the dry run passed.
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

ROOT = Path(__file__).resolve().parent.parent
EXIT_OK = 0
EXIT_FAILED = 1
STEP_SECONDS = 86400
GIT = "git"
MAKE = "make"
GH = "gh"
REV_PARSE = "rev-parse"
DASH_B = "-B"
HEAD = "HEAD"
DASH_M = "-m"
FIRST = "--first"
MAKE_FIRST = "FIRST=--first"
BODY = "--body"
DEFAULT = "store_true"
TAIL = 1500
SHOWN = 10
PAUSE = 10
LIST_SECONDS = 120

# flavour: (folder, tag prefix, release workflow, title name)
FLAVOURS = {
    "bash": ("bash", "v", "release.yml", "Bash"),
    "docker-compose": ("docker-compose", "compose-v",
                       "docker-compose-release.yml", "Compose"),
    "docker": ("docker", "dockerfile-v", "dockerfile-release.yml",
               "Dockerfile"),
    "java": ("java", "java-v", "java-release.yml", "Java"),
    "markdown": ("markdown", "markdown-v", "markdown-release.yml",
                 "Markdown"),
    "python": ("python", "python-v", "python-release.yml", "Python"),
}


class ShipReleaseError(Exception):
    """A step failed; nothing after it was done."""


def _note(**facts: object) -> None:
    # A record of an outward step, for the person who reads the log.
    events.log(ROOT, "ship_release", events.STEP, **facts)


def run(command: list[str], *, cwd: Path = ROOT,
        capture: bool = True) -> str:
    """Run a command, and refuse when it fails.

    Args:
        command: The command and its arguments.
        cwd: The folder to run it in.
        capture: Keep what it prints, and return it.

    Returns:
        What it printed, without the end, when it is kept.

    Raises:
        ShipReleaseError: The command failed.
    """
    done = subprocess.run(command, cwd=cwd, capture_output=capture,
                          text=True, check=False, timeout=STEP_SECONDS)
    if done.returncode != 0:
        detail = f":\n{done.stdout}{done.stderr}" if capture else ""
        raise ShipReleaseError(f"{' '.join(command[:3])} failed{detail}")
    return done.stdout.strip() if capture else ""


def check_start() -> None:
    """Refuse to start unless main is clean and level with the remote.

    Raises:
        ShipReleaseError: It is not.
    """
    if run([GIT, REV_PARSE, "--abbrev-ref", HEAD]) != "main":
        raise ShipReleaseError("not on main")
    if run([GIT, "status", "--porcelain"]):
        raise ShipReleaseError("there are uncommitted changes")
    run([GIT, "fetch", "--quiet", "origin"])
    if run([GIT, REV_PARSE, HEAD]) != run([GIT, REV_PARSE, "origin/main"]):
        raise ShipReleaseError(
            "main is not level with origin/main: push or pull first"
        )


def find_run(listing: list[str], attempts: int,
             pause: int) -> list[dict[str, int]]:
    """Look for the run of a workflow until it appears.

    Args:
        listing: The command that lists the run.
        attempts: How many times to look.
        pause: The seconds to wait between looks.

    Returns:
        The runs that were found, or none if none appeared.
    """
    runs: list[dict[str, int]] = []
    for attempt in range(attempts):
        runs = json.loads(run(listing) or "[]")
        if runs or attempt == attempts - 1:
            break
        time.sleep(pause)
    return runs


def wait_for_run(workflow: str, sha: str, event: str = "push",
                 attempts: int = 30, pause: int = PAUSE) -> None:
    """Wait for the run of a workflow on a commit, and for its end.

    Args:
        workflow: The workflow file.
        sha: The commit.
        event: The event that starts the run.
        attempts: How many times to look for the run.
        pause: The seconds to wait between looks.

    Raises:
        ShipReleaseError: No run appeared, or it did not succeed.
    """
    listing = [GH, "run", "list", "--workflow", workflow, "--commit", sha,
               "--event", event, "--json", "databaseId", "--limit", "1"]
    runs = find_run(listing, attempts, pause)
    if not runs:
        raise ShipReleaseError(
            f"no {workflow} run appeared for commit {sha[:SHOWN]}"
        )
    done = subprocess.run(
        [GH, "run", "watch", str(runs[0]["databaseId"]), "--exit-status"],
        cwd=ROOT, capture_output=True, text=True, check=False,
        timeout=STEP_SECONDS,
    )
    if done.returncode != 0:
        raise ShipReleaseError(
            f"{workflow} did not succeed for commit {sha[:SHOWN]}:\n"
            f"{done.stdout[-TAIL:]}{done.stderr[-TAIL:]}"
        )


def dry_run(tag: str, version: str, where: Path, *, first: bool) -> None:
    """Show what the bump would change.

    Args:
        tag: The tag of the release.
        version: The version.
        where: The folder of the flavour.
        first: Whether this is the first release.
    """
    print(f"dry run: the bump {tag} would change:")
    bump = ["python3", DASH_B, DASH_M, "tools.bump_version", "--version",
            version, "--dry-run"] + ([FIRST] if first else [])
    print(run(bump, cwd=where))
    print("dry run: nothing written, pushed or merged")


def bump_and_merge(tag: str, version: str, where: Path, name: str, *,
                   first: bool) -> None:
    """Bump on a branch and merge it through a pull request.

    Args:
        tag: The tag of the release.
        version: The version.
        where: The folder of the flavour.
        name: The name of the flavour in titles.
        first: Whether this is the first release.
    """
    print(f"1. branch release/{tag} and the bump")
    _note(step="bump", tag=tag)
    run([GIT, "checkout", "-q", "-b", f"release/{tag}"])
    make_bump = [MAKE, "bump", f"VERSION={version}"]
    run(make_bump + ([MAKE_FIRST] if first else []), cwd=where)
    print("2. pull request, checks, merge")
    _note(step="pull request and merge", tag=tag)
    run([sys.executable, DASH_B, DASH_M, "tools.ship", DASH_M,
         f"{name} checker {version}: bump and CHANGELOG", BODY,
         "Release bump made by tools/ship_release.py.", "--all", "--merge"],
        capture=False)


def release_and_install(tag: str, workflow: str, where: Path, *,
                        install: bool) -> None:
    """Make the release, wait for its workflow, and install the plugin.

    Args:
        tag: The tag of the release.
        workflow: The release workflow file.
        where: The folder of the flavour.
        install: Install the plugin at the end.
    """
    sha = run([GIT, REV_PARSE, HEAD])
    print(f"3. make release TAG={tag}")
    _note(step="make release", tag=tag)
    run([MAKE, "release", f"TAG={tag}"], cwd=where, capture=False)
    print(f"4. waiting for {workflow}")
    _note(step="wait for the release workflow", tag=tag)
    wait_for_run(workflow, sha)
    if install:
        print("5. make plugin-install")
        _note(step="plugin install", tag=tag)
        run([MAKE, "plugin-install"], cwd=where, capture=False)
        print("done: run /reload-plugins in Claude Code")
    else:
        print("done")


def ship_release(flavour: str, version: str, *, first: bool,
                 dry: bool, install: bool) -> None:
    """Make the release of one flavour.

    Args:
        flavour: The flavour.
        version: The version.
        first: Whether this is the first release.
        dry: Show the bump and stop.
        install: Install the plugin at the end.
    """
    folder, prefix, workflow, name = FLAVOURS[flavour]
    tag = f"{prefix}{version}"
    where = ROOT / folder
    check_start()
    if dry:
        dry_run(tag, version, where, first=first)
        return
    bump_and_merge(tag, version, where, name, first=first)
    release_and_install(tag, workflow, where, install=install)


def main(argv: Sequence[str] | None = None) -> int:
    """Make the release that the command line asks for.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="ship_release", description="Release one flavour."
    )
    parser.add_argument("--flavour", required=True, choices=sorted(FLAVOURS))
    parser.add_argument("--version", required=True)
    parser.add_argument(FIRST, action=DEFAULT)
    parser.add_argument("--dry-run", action=DEFAULT)
    parser.add_argument("--no-install", action=DEFAULT)
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        ship_release(args.flavour, args.version, first=args.first,
                     dry=args.dry_run, install=not args.no_install)
    except ShipReleaseError as problem:
        print(f"ship_release: {problem}", file=sys.stderr)
        return EXIT_FAILED
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
