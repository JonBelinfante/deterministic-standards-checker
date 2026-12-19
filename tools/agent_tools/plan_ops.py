#!/usr/bin/env python3
# python-kind: script
"""Choose the next tasks of a delivery plan, and mark one done.

Usage:
    python3 -B -m tools.agent_tools.plan_ops ready PLAN [--jon]
    python3 -B -m tools.agent_tools.plan_ops status PLAN TASK
        --flavour FLAVOUR [--gate GATE]... [--date TEXT]

`ready` lists the tasks that can start now: not done, every dependency
done, and not waiting for Jon unless --jon is given. For each, it gives
the paths its text names and the other ready tasks that name the same
path, and it groups the tasks so that no two in a group overlap. A
group can run in parallel; a pair that overlaps, such as two tasks that
both edit the same Makefile, goes in separate groups.

`status` runs the gates (default: test) for the flavour, and only if
they pass adds the task's row to the plan's status table. It refuses a
task that is not in the plan, whose dependencies are not done, or that
is already done.

Exit codes:
    0  the answer was printed, or the row was added.
    1  the gates failed, so no row was added.
    2  the plan has problems, the task cannot be marked, or the path is
       outside the repository.
    3  the plan could not be read, or a gate could not run.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import datetime
from pathlib import Path
import sys

from tools.agent_tools import common, plan, takeback

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
READY = "ready"
PLAN = "plan"
TASK = "task"
DEFAULT_GATES = ("test",)
MONTHS = takeback.MONTHS


def _read(root: Path, name: str) -> tuple[Path, plan.Plan]:
    path = common.inside(root, name)
    try:
        found = plan.read(path.read_text(encoding=ENCODING))
    except (OSError, UnicodeDecodeError) as error:
        message = f"cannot read the plan: {name}"
        raise common.CannotRunError(message) from error
    if found.problems:
        message = f"the plan does not pass plan_lint: {found.problems[0]}"
        raise common.UsageError(message)
    return path, found


def ready(root: Path, name: str, *, jon: bool) -> dict[str, object]:
    """Say which tasks can start, and which can run together.

    Args:
        root: The root of the repository.
        name: The plan, from the root.
        jon: Whether to include tasks that wait for Jon.

    Returns:
        The tasks with their paths and overlaps, and the groups.
    """
    found = _read(root, name)[1]
    tasks = plan.ready(found, jon=jon)
    return {
        "ready": [
            {
                TASK: task.name,
                "waits_for_jon": task.jon,
                "paths": sorted(plan.paths_of(task)),
                "overlaps": {
                    other.name: plan.overlaps(task, other)
                    for other in tasks
                    if other is not task and plan.overlaps(task, other)
                },
            }
            for task in tasks
        ],
        "groups": plan.batches(tasks),
    }


def _check_markable(found: plan.Plan, task: str) -> None:
    names = {one.name: one for one in found.tasks}
    if task not in names:
        message = f"the task is not in the plan: {task}"
        raise common.UsageError(message)
    if task in found.done:
        message = f"{task} is already done"
        raise common.UsageError(message)
    unmet = [other for other in names[task].depends
             if other not in found.done]
    if unmet:
        message = f"{task} depends on tasks not done: {', '.join(unmet)}"
        raise common.UsageError(message)


def _today() -> str:
    day = datetime.date.today()
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def mark(root: Path, arguments: argparse.Namespace) -> int:
    """Run the gates and, if they pass, add the status row.

    Args:
        root: The root of the repository.
        arguments: The command line.

    Returns:
        The exit code.
    """
    path, found = _read(root, arguments.plan)
    _check_markable(found, arguments.task)
    gates = arguments.gate or list(DEFAULT_GATES)
    code, results = takeback.run_gates(arguments.flavour, gates, None)
    answer = {TASK: arguments.task, "gates": results, "added": False}
    if code == 0:
        text = plan.add_status(
            path.read_text(encoding=ENCODING), arguments.task,
            arguments.date or _today(),
        )
        path.write_text(text, encoding=ENCODING)
        answer["added"] = True
    sys.stdout.write(common.render(answer))
    return EXIT_OK if code == 0 else EXIT_FAILED


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="plan_ops", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser(READY)
    one.add_argument(PLAN)
    one.add_argument("--jon", action="store_true")
    two = commands.add_parser("status")
    two.add_argument(PLAN)
    two.add_argument(TASK)
    two.add_argument("--flavour", required=True)
    two.add_argument("--gate", action="append", default=[])
    two.add_argument("--date", default="")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Run the command line.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    try:
        if arguments.command == READY:
            answer = ready(root, arguments.plan, jon=arguments.jon)
            sys.stdout.write(common.render(answer))
            return EXIT_OK
        return mark(root, arguments)
    except common.UsageError as error:
        print(f"plan_ops: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"plan_ops: {error}", file=sys.stderr)
        return EXIT_CANNOT


if __name__ == "__main__":
    sys.exit(main())
