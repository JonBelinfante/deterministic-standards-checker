#!/usr/bin/env python3
# python-kind: script
"""Check that a delivery plan can be run.

Usage:
    python3 -B -m tools.agent_tools.plan_lint PLAN

PLAN is a path from the root of the repository. Each task table has the
columns ID, Task, Depends on and Done when. A task depends on task IDs
and ranges of them ("A-3 to A-5"), separated by commas, on Jon, or on
none. The answer is JSON on standard output: the problems, the tasks in
an order that respects their dependencies (ties broken by ID), and
warnings. A warning does not fail the plan: it names a task that is only
a command, or is under eight words, which is better merged into the task
next to it or run without an agent.

Exit codes:
    0  the plan can be run.
    1  the plan has problems, each one printed.
    2  a path outside the repository.
    3  the plan could not be read.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from tools.agent_tools import common, plan

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3


def _read(root: Path, name: str) -> str:
    path = common.inside(root, name)
    try:
        return path.read_text(encoding=ENCODING)
    except (OSError, UnicodeDecodeError) as error:
        message = f"cannot read the plan: {name}"
        raise common.CannotRunError(message) from error


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Check the plan that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="plan_lint", description="Check that a delivery plan can be run."
    )
    parser.add_argument("plan")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        found = plan.read(_read(root, arguments.plan))
    except common.UsageError as error:
        print(f"plan_lint: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"plan_lint: {error}", file=sys.stderr)
        return EXIT_CANNOT
    answer = {"passed": not found.problems, "problems": list(found.problems),
              "order": list(found.order), "warnings": plan.warnings(found)}
    sys.stdout.write(common.render(answer))
    return EXIT_FAILED if found.problems else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
