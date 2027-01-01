#!/usr/bin/env python3
# python-kind: script
"""Count what rough detectors find in pinned real code.

Usage:
    python3 -B -m tools.agent_tools.proxy_run --detectors FILE.py
        --files LIST.json --seed N --sample K

LIST.json is a flavour's real-files.json: an object whose `files` each
have a `path` from the root of the repository, a `set` of `proxy` or
`held-back`, and a `sha256`. Only the proxy set is opened. The
detectors file defines DETECTORS, a dictionary from a rule to a
function that takes a file's text and returns line numbers.

For each rule the answer gives the number of hits and K of them,
chosen with the seed from the sorted hits, so two runs give two
readers the same evidence.

Exit codes:
    0  the detectors ran.
    1  a file of the proxy set is missing or has changed.
    2  a list in another form, or a path outside the repository.
    3  the detectors could not be run.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Sequence
import hashlib
import json
from pathlib import Path
import random
import sys

from tools.agent_tools import common, events

ROOT = Path(__file__).resolve().parents[2]
CHILD = Path(__file__).resolve().parent / "proxy_child.py"
ENCODING = "utf-8"
SECONDS = 600
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
SETS = ("proxy", "held-back")
PROXY = "proxy"
SET = "set"
DIGEST = "sha256"
PATH = "path"
PROBLEMS = "problems"


def _listed(path: Path) -> list[dict[str, str]]:
    try:
        files = json.loads(path.read_text(encoding=ENCODING))["files"]
        shaped = [
            {key: str(entry[key]) for key in (PATH, SET, DIGEST)}
            for entry in files
        ]
    except (OSError, ValueError, TypeError, KeyError) as error:
        message = f"{path.name} is not a list of files with path, set, sha256"
        raise common.UsageError(message) from error
    for entry in shaped:
        if entry[SET] not in SETS:
            message = f"{entry[PATH]}: the set is not proxy or held-back"
            raise common.UsageError(message)
    proxy = [entry for entry in shaped if entry[SET] == PROXY]
    return sorted(proxy, key=lambda entry: entry[PATH])


def _changes(files: list[dict[str, str]], root: Path) -> Iterator[str]:
    for entry in files:
        path = common.inside(root, entry[PATH])
        if not path.is_file():
            yield f"{entry[PATH]}: the file is missing"
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry[DIGEST]:
            yield f"{entry[PATH]}: the file has changed"


def _run(
    detectors: Path, files: list[dict[str, str]], root: Path
) -> dict[str, dict[str, list[object]]]:
    names = [entry[PATH] for entry in files]
    command = [sys.executable, "-I", "-B", str(CHILD), str(detectors),
               str(root), *names]
    done = common.run(command, root, SECONDS)
    if done.code != EXIT_OK:
        last = (done.output.strip().splitlines() or ["no output"])[-1]
        message = f"the detectors failed: {last}"
        raise common.CannotRunError(message)
    try:
        return json.loads(done.output)
    except ValueError as error:
        message = "the detectors printed something; they must only return"
        raise common.CannotRunError(message) from error


def _rule(
    hits: list[list[object]], seed: int, size: int
) -> dict[str, object]:
    ordered = sorted(hits)
    chosen = random.Random(seed).sample(ordered, min(size, len(ordered)))
    return {
        "hits": len(ordered),
        "files": len({hit[0] for hit in ordered}),
        "sample": [
            {PATH: hit[0], "line": hit[1]} for hit in sorted(chosen)
        ],
    }


def _report(
    arguments: argparse.Namespace, root: Path
) -> dict[str, object]:
    detectors = common.inside(root, arguments.detectors)
    files = _listed(common.inside(root, arguments.files))
    problems = list(_changes(files, root))
    if problems:
        return {PROBLEMS: problems}
    found = _run(detectors, files, root)
    return {
        PROBLEMS: [],
        "files_run": len(files),
        "unreadable": sorted(found["unreadable"]),
        "rules": {
            rule: _rule(hits, arguments.seed, arguments.sample)
            for rule, hits in found["hits"].items()
        },
    }


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Run the detectors that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="proxy_run", description="Run rough detectors on real code."
    )
    parser.add_argument("--detectors", required=True)
    parser.add_argument("--files", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--sample", type=int, required=True)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        with events.timed(root, "proxy_run", sample=arguments.sample):
            report = _report(arguments, root.resolve())
    except common.UsageError as error:
        print(f"proxy_run: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"proxy_run: {error}", file=sys.stderr)
        return EXIT_CANNOT
    sys.stdout.write(common.render(report))
    return EXIT_FAILED if report[PROBLEMS] else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
