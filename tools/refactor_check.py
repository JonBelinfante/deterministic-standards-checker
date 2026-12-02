#!/usr/bin/env python3
# python-kind: script
"""Gate a behaviour-preserving refactor with local checks.

Usage:
    python3 -B -m tools.refactor_check save FLAVOUR SNAPSHOT
    python3 -B -m tools.refactor_check check FLAVOUR SNAPSHOT FILE...

Run it from the repository root. The flavour is bash, docker-compose or
dockerfile. The verdicts must not change, the tests must pass, and the
functions in the changed files must be at or under the complexity
limit. Nothing is judged by a model.

`save` runs the checker once, with JSON output, over every sample file
of the flavour (the golden samples, the reference files, and for Bash
the portability corpus and for Dockerfile the corpus) and writes the
output and exit status to SNAPSHOT. Run it before the refactor.

`check` runs after it, prints three lines and exits 0 only when all
three pass:

    complexity  every function in the named files scores at most 8
                (tools/complexity.py)
    tests       the flavour's suite passes (tools/t.py; failures are
                listed)
    verdicts    the same run gives the same bytes as SNAPSHOT (the first
                difference is shown)

Coverage is not run here. It is the release gate's (make py-branch),
once per batch of refactors.

Exit codes:
    0  the snapshot was saved, or all three checks passed.
    1  a check failed.
    2  a usage error.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
import difflib
from pathlib import Path
import subprocess
import sys
from typing import NamedTuple

from tools import complexity
from tools import t as test_runner

ROOT = Path(__file__).resolve().parent.parent
ENCODING = "utf-8"
NEWLINE = "\n"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
RUN_SECONDS = 3600
SHOWN_LINES = 12
YAML_SUFFIXES = (".yaml", ".yml")
DOCKERFILE = "Dockerfile"
SAVE = "save"
CHECK = "check"
DASH_B = "-B"
TESTDATA = "testdata"
MINIMUM = 3
WITH_FILES = 4
USAGE = ("usage: refactor_check.py save FLAVOUR SNAPSHOT | "
         "check FLAVOUR SNAPSHOT FILE...")


def is_shell(name: str) -> bool:
    """Say whether a file name is a Bash sample.

    Args:
        name: The file name.

    Returns:
        True for a `.sh` file.
    """
    return name.endswith(".sh")


def is_yaml(name: str) -> bool:
    """Say whether a file name is a Compose sample.

    Args:
        name: The file name.

    Returns:
        True for a `.yaml` or `.yml` file.
    """
    return name.endswith(YAML_SUFFIXES)


def is_dockerfile(name: str) -> bool:
    """Say whether a file name is a Dockerfile sample.

    Args:
        name: The file name.

    Returns:
        True for `Dockerfile`, `*.Dockerfile` and `Dockerfile.*`.
    """
    return (name == DOCKERFILE or name.endswith(f".{DOCKERFILE}")
            or name.startswith(f"{DOCKERFILE}."))


class Flavour(NamedTuple):
    """Where a flavour keeps its code and its sample files.

    Attributes:
        folder: The folder of the flavour.
        package: The package that holds the checker.
        places: The folders, below the flavour's, that hold samples.
        wanted: Says whether a file name is a sample.
    """

    folder: str
    package: str
    places: list[str]
    wanted: Callable[[str], bool]


FLAVOURS = {
    "bash": Flavour("bash", "bashcheck", [TESTDATA, "tests/portability"],
                    is_shell),
    "docker-compose": Flavour("docker-compose", "composecheck", [TESTDATA],
                              is_yaml),
    "dockerfile": Flavour("docker", "dockerfilecheck", [TESTDATA, "corpus"],
                          is_dockerfile),
}


def files_in(
    base: Path, place: str, wanted: Callable[[str], bool]
) -> list[str]:
    """List the sample files in one folder.

    Args:
        base: The folder of the flavour.
        place: The folder below it.
        wanted: Says whether a file name is a sample.

    Returns:
        The paths relative to the flavour's folder, with `/`.
    """
    return [path.relative_to(base).as_posix()
            for path in (base / place).rglob("*")
            if path.is_file() and wanted(path.name)]


def samples(flavour: str) -> list[str]:
    """List the sample files of a flavour.

    Args:
        flavour: The flavour.

    Returns:
        The paths relative to the flavour's folder, with `/`, sorted.
    """
    where = FLAVOURS[flavour]
    base = ROOT / where.folder
    found: list[str] = []
    for place in where.places:
        found += files_in(base, place, where.wanted)
    return sorted(found)


def verdicts(flavour: str) -> str:
    """Run the checker over the samples of a flavour.

    Args:
        flavour: The flavour.

    Returns:
        Everything it printed, and its exit status.
    """
    where = FLAVOURS[flavour]
    done = subprocess.run(
        [sys.executable, DASH_B, "-m", where.package, CHECK, "--root", ".",
         "--format", "json", *samples(flavour)],
        cwd=ROOT / where.folder, capture_output=True, text=True, check=False,
        timeout=RUN_SECONDS,
    )
    return done.stdout + done.stderr + f"exit {done.returncode}\n"


def over_limit(paths: Sequence[str]) -> list[str]:
    """Find the functions over the complexity limit in some files.

    Args:
        paths: The files, relative to the repository.

    Returns:
        `path:line name score` for each function over the limit.
    """
    found = []
    for path in paths:
        text = (ROOT / path).read_text(encoding=ENCODING)
        found += [f"{path}:{line} {name} {value}"
                  for name, line, value in complexity.functions(text)
                  if value > complexity.LIMIT]
    return found


def first_difference(before: str, after: str) -> str:
    """Show the start of the difference between two texts.

    Args:
        before: The text before.
        after: The text after.

    Returns:
        The first lines of a unified difference.
    """
    lines = list(difflib.unified_diff(
        before.splitlines(), after.splitlines(), "before", "after",
        lineterm="", n=1,
    ))
    return NEWLINE.join(lines[:SHOWN_LINES])


def run_tests(flavour: str) -> bool:
    """Run the suite of a flavour and print its summary.

    Args:
        flavour: The flavour.

    Returns:
        True when the suite passed.
    """
    folder = ROOT / FLAVOURS[flavour].folder
    done = subprocess.run(
        [sys.executable, DASH_B, "-m", "unittest", "discover", "-s", "tests",
         "-t", "."],
        cwd=folder, capture_output=True, text=True, check=False,
        timeout=RUN_SECONDS,
    )
    summary = test_runner.summarise(done.stderr + done.stdout)
    print("tests       " + " | ".join(summary))
    return done.returncode == 0


def same_verdicts(flavour: str, snapshot: str) -> bool:
    """Compare today's verdicts with the saved ones.

    Args:
        flavour: The flavour.
        snapshot: The file that `save` wrote.

    Returns:
        True when they are the same bytes.
    """
    before = Path(snapshot).read_text(encoding=ENCODING)
    after = verdicts(flavour)
    if after == before:
        print(f"verdicts    identical ({len(samples(flavour))} files)")
        return True
    print("verdicts    CHANGED:\n" + first_difference(before, after))
    return False


def check(flavour: str, snapshot: str, paths: Sequence[str]) -> int:
    """Run the three checks.

    Args:
        flavour: The flavour.
        snapshot: The file that `save` wrote.
        paths: The changed files.

    Returns:
        0 when all three passed, else 1.
    """
    over = over_limit(paths)
    if over:
        detail = f"over {complexity.LIMIT}:\n  " + "\n  ".join(over)
        print(f"complexity  {detail}")
        print("tests       not run: fix the complexity first")
        return EXIT_FAILED
    print("complexity  ok")
    tests_passed = run_tests(flavour)
    verdicts_kept = same_verdicts(flavour, snapshot)
    return EXIT_OK if tests_passed and verdicts_kept else EXIT_FAILED


def valid(arguments: Sequence[str]) -> bool:
    """Say whether the arguments are a command that this tool knows.

    Args:
        arguments: The arguments after the program name.

    Returns:
        True for `save` with a flavour and a snapshot, or `check` with
        those and at least one file.
    """
    if len(arguments) < MINIMUM:
        return False
    action, flavour = arguments[0], arguments[1]
    if action not in (SAVE, CHECK) or flavour not in FLAVOURS:
        return False
    return action == SAVE or len(arguments) >= WITH_FILES


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = sys.argv[1:] if argv is None else list(argv)
    if not valid(arguments):
        print(USAGE, file=sys.stderr)
        return EXIT_USAGE
    action, flavour, snapshot, paths = (*arguments[:MINIMUM],
                                        arguments[MINIMUM:])
    if action == SAVE:
        with open(snapshot, "w", encoding=ENCODING, newline=NEWLINE) as out:
            out.write(verdicts(flavour))
        print(f"saved the verdicts on {len(samples(flavour))} files to "
              f"{snapshot}")
        return EXIT_OK
    return check(flavour, snapshot, paths)


if __name__ == "__main__":
    sys.exit(main())
