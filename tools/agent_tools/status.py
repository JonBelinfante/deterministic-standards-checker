#!/usr/bin/env python3
# python-kind: script
"""Show what the build's tools and agents are doing, from the logs.

Usage:
    python3 -B -m tools.agent_tools.status
        [--stall MINUTES] [--now TIME] [--summary] [--recent N]

It reads .agent/events.jsonl in this checkout and in every git
worktree of it (see events.py), and prints one line for each checkout
that has events: its state, the step that is open, and the time since
its last event. The state is `running` while a step is open, `STALLED`
when a step is open and nothing has been written for the stall time
(10 minutes by default), and `idle` when no step is open. A long step
that writes progress lines is not stalled while it does.

The hook call_trace.py also writes each command, file change and agent
call of Claude, so an open step may be a command an agent runs. When
the last event is a `wait` (Claude asked for permission), the state is
`WAITING` and the line gives the message. With --recent N it lists the
last N events of every checkout, newest last.

With --summary it adds the seconds spent in each tool and phase, from
the end events. The time is given by --now, in the form of the log
(2026-12-31T18:00:00Z), for a repeatable report; the default is the
clock. The command writes nothing.

Exit codes:
    0  the report was written.
    2  a time that is not in the form of the log.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Sequence
import datetime
import json
from pathlib import Path
import subprocess
import sys

from tools.agent_tools import common, events

ROOT = Path(__file__).resolve().parents[2]
EXIT_OK = 0
EXIT_USAGE = 2
STALL_MINUTES = 10
SECONDS_IN_MINUTE = 60
WORKTREE = "worktree "
RUNNING = "running"
STALLED = "STALLED"
IDLE = "idle"
WAITING = "WAITING"
MESSAGE = "message"
TOOL = "tool"
EVENT = "event"
TIME = "time"
SKIP = (TIME, EVENT, "seconds", "ok", TOOL)
GIT_SECONDS = 30


def _parse(text: str) -> datetime.datetime:
    try:
        parsed = datetime.datetime.strptime(text, events.STAMP)
    except ValueError as error:
        message = f"not a time in the form of the log: {text}"
        raise common.UsageError(message) from error
    return parsed.replace(tzinfo=datetime.timezone.utc)


def _given(text: str) -> datetime.datetime:
    if text:
        return _parse(text)
    return datetime.datetime.now(datetime.timezone.utc)


def checkouts(root: Path) -> list[Path]:
    """List the repository and its worktrees.

    Args:
        root: The repository.

    Returns:
        The repository first, then each worktree, in git's order.
    """
    command = ["git", "-C", str(root), "worktree", "list", "--porcelain"]
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, check=False,
            timeout=GIT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired):
        return [root]
    found = [
        Path(line[len(WORKTREE):]) for line in done.stdout.splitlines()
        if line.startswith(WORKTREE)
    ]
    return found or [root]


def _key(record: dict[str, object]) -> str:
    # The facts that name a step, so an end finds its start.
    facts = {name: value for name, value in record.items()
             if name not in SKIP}
    return f"{record.get(TOOL)} {json.dumps(facts, sort_keys=True)}"


def open_steps(records: list[dict[str, object]]) -> list[str]:
    """Find the steps that started and have not ended.

    Args:
        records: The events of one checkout, oldest first.

    Returns:
        A description of each open step, oldest first.
    """
    open_: dict[str, None] = {}
    for record in records:
        kind = record.get(EVENT)
        if kind == events.START:
            open_[_key(record)] = None
        elif kind == events.END:
            open_.pop(_key(record), None)
    return list(open_)


def _state(opened: list[str], age: float, stall: float) -> str:
    if not opened:
        return IDLE
    return STALLED if age >= stall else RUNNING


def describe(
    name: str, records: list[dict[str, object]],
    now: datetime.datetime, stall_minutes: int,
) -> str:
    """Give the status line of one checkout.

    Args:
        name: How to name the checkout.
        records: Its events, oldest first.
        now: The time to measure from.
        stall_minutes: The quiet time after which a step is stalled.

    Returns:
        One line: name, state, open step, time since the last event.
    """
    last = _parse(str(records[-1][TIME]))
    age = (now - last).total_seconds()
    opened = open_steps(records)
    state = _state(opened, age, stall_minutes * SECONDS_IN_MINUTE)
    step = opened[-1] if opened else str(records[-1].get(TOOL))
    if records[-1].get(EVENT) == events.WAIT:
        state = WAITING
        step = str(records[-1].get(MESSAGE))
    minutes = int(age // SECONDS_IN_MINUTE)
    return f"{name}  {state}  {step}  last event {minutes} min ago"


def summary(records: list[dict[str, object]]) -> list[str]:
    """Add up the seconds each tool and phase took.

    Args:
        records: The events of every checkout.

    Returns:
        One line for each tool and phase, longest first, then by name.
    """
    total: Counter[str] = Counter()
    count: Counter[str] = Counter()
    for record in records:
        if record.get(EVENT) == events.END:
            key = _key(record)
            total[key] += float(str(record.get("seconds", 0)))
            count[key] += 1
    ordered = sorted(total, key=lambda key: (-total[key], key))
    return [
        f"{total[key]:9.1f} s  {count[key]:4} x  {key}" for key in ordered
    ]


def recent(
    root: Path, count: int
) -> list[str]:
    """List the last events of every checkout.

    Args:
        root: The repository.
        count: How many events to list.

    Returns:
        One line for each event, oldest first: time, checkout, tool,
        event and the facts.
    """
    found: list[tuple[str, str]] = []
    for checkout in checkouts(root):
        for record in events.read(checkout):
            facts = {name: value for name, value in record.items()
                     if name not in (*SKIP[:2], TOOL)}
            line = (f"{record[TIME]}  {_name(root, checkout)}  "
                    f"{record.get(TOOL)} {record.get(EVENT)}  "
                    f"{json.dumps(facts, sort_keys=True)}")
            found.append((str(record[TIME]), line))
    found.sort(key=lambda pair: pair[0])
    return [line for _, line in found[-count:]]


def _name(root: Path, checkout: Path) -> str:
    if checkout == root:
        return "main"
    return checkout.name


def report(
    root: Path, now: datetime.datetime, stall_minutes: int, *, totals: bool
) -> list[str]:
    """Write the status report.

    Args:
        root: The repository.
        now: The time to measure from.
        stall_minutes: The quiet time after which a step is stalled.
        totals: Whether to add the time spent in each tool and phase.

    Returns:
        The lines of the report.
    """
    lines = []
    everything: list[dict[str, object]] = []
    for checkout in checkouts(root):
        records = events.read(checkout)
        if records:
            lines.append(
                describe(_name(root, checkout), records, now, stall_minutes)
            )
            everything.extend(records)
    if not lines:
        lines.append("no events yet")
    if totals:
        lines.extend(["", *summary(everything)])
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    """Print the status report.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="status", description="Show what the build is doing."
    )
    parser.add_argument("--stall", type=int, default=STALL_MINUTES,
                        metavar="MINUTES")
    parser.add_argument("--now", default="", metavar="TIME")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--recent", type=int, default=0, metavar="N")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        now = _given(arguments.now)
    except common.UsageError as error:
        print(f"status: {error}", file=sys.stderr)
        return EXIT_USAGE
    lines = report(ROOT, now, arguments.stall, totals=arguments.summary)
    if arguments.recent:
        lines = [*lines, "", *recent(ROOT, arguments.recent)]
    sys.stdout.write("\n".join(lines) + "\n")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
