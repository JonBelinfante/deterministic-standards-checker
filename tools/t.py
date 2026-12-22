#!/usr/bin/env python3
# python-kind: script
"""Run a flavour's tests and print only what matters.

Usage:
    python3 tools/t.py FLAVOUR [--coverage]

The flavour is bash, docker-compose, dockerfile, java, markdown or python.
The output is the failing tests, the first line of each failure, and
the summary. With `--coverage` (docker-compose, dockerfile, java,
markdown and python) it then runs the line and branch coverage gates and
prints the last line of each.

Exit codes:
    0  everything passed.
    1  a test or a coverage gate failed.
    2  a usage error.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
BASH = "bash"
PYTHON = "python"
MARKDOWN = "markdown"
JAVA = "java"
FLAVOURS = {BASH: BASH, "docker-compose": "docker-compose",
            "dockerfile": "docker", JAVA: JAVA, MARKDOWN: MARKDOWN,
            PYTHON: PYTHON}
# The Java, Markdown and Python checkers need Python 3.12 or later
# (Java decision 006, Markdown decision 006, Python decision 001).
INTERPRETERS = {JAVA: "python3.12", MARKDOWN: "python3.12",
                PYTHON: "python3.12"}
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
RUN_SECONDS = 3600
FAILURE = re.compile(r"^(FAIL|ERROR): ")
CLOSING = re.compile(r"^(Ran \d+ tests?|OK|FAILED)\b")
ERROR_LINE = re.compile(r"^\w*(Error|Exception)\b.*")
USAGE = ("usage: t.py bash|docker-compose|dockerfile|java|markdown|python"
         " [--coverage]")
MAX_SHOWN = 200
INDENT = "    "


def summarise(output: str) -> list[str]:
    """Pick the lines worth reading from a unittest run.

    Args:
        output: The output of the run.

    Returns:
        Each FAIL or ERROR header, its error line, and the closing line.
    """
    lines = output.splitlines()
    kept: list[str] = []
    for index, line in enumerate(lines):
        if FAILURE.match(line):
            kept.append(line)
            kept += error_line(lines[index + 1:])
    kept += [line for line in lines if CLOSING.match(line)]
    return kept


def error_line(later_lines: list[str]) -> list[str]:
    """Find the first error line after a failure header.

    Args:
        later_lines: The lines after the header.

    Returns:
        The line, indented, or nothing if the next failure is first.
    """
    for later in later_lines:
        if ERROR_LINE.match(later) or later.startswith("AssertionError"):
            return [INDENT + later[:MAX_SHOWN]]
        if FAILURE.match(later):
            return []
    return []


def run(flavour: str, *, coverage: bool) -> int:
    """Run the tests of one flavour.

    Args:
        flavour: The name of the flavour.
        coverage: Also run the coverage gates when the tests pass.

    Returns:
        The exit code.
    """
    if coverage and flavour == BASH:
        print("t: --coverage is for docker-compose and dockerfile only",
              file=sys.stderr)
        return EXIT_USAGE
    folder = ROOT / FLAVOURS[flavour]
    interpreter = INTERPRETERS.get(flavour, sys.executable)
    done = subprocess.run(
        [interpreter, "-B", "-m", "unittest", "discover", "-s", "tests",
         "-t", "."],
        cwd=folder, capture_output=True, text=True, check=False,
        timeout=RUN_SECONDS,
    )
    print("\n".join(summarise(done.stderr + done.stdout)))
    code = EXIT_OK if done.returncode == 0 else EXIT_FAILED
    if coverage and code == EXIT_OK:
        return run_coverage(folder)
    return code


def run_coverage(folder: Path) -> int:
    """Run the line and branch coverage gates.

    Args:
        folder: The folder of the flavour.

    Returns:
        1 if either gate failed, else 0.
    """
    code = EXIT_OK
    for target in ("py-coverage", "py-branch"):
        gate = subprocess.run(
            ["make", target], cwd=folder, capture_output=True, text=True,
            check=False, timeout=RUN_SECONDS,
        )
        print((gate.stdout.strip().splitlines() or [target])[-1])
        code = code or (EXIT_OK if gate.returncode == 0 else EXIT_FAILED)
    return code


def main(argv: Sequence[str] | None = None) -> int:
    """Run the tests that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = sys.argv[1:] if argv is None else list(argv)
    if not arguments or arguments[0] not in FLAVOURS:
        title = "Run a flavour's tests and print only what matters."
        print(f"{title}\n{USAGE}", file=sys.stderr)
        return EXIT_USAGE
    return run(arguments[0], coverage="--coverage" in arguments[1:])


if __name__ == "__main__":
    sys.exit(main())
