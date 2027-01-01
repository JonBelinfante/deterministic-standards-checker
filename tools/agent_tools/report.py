#!/usr/bin/env python3
# python-kind: script
"""Report where the build's time goes, from the transcripts and logs.

Usage:
    python3 -B -m tools.agent_tools.report
        [--transcripts DIR] [--since DATE] [--idle MINUTES]

It reads the transcript of every subagent in DIR (by default the
Claude project folder of this repository) and splits the time of each
agent into model time (the agent is working it out), tool time (a tool
call is running) and idle time (nothing was said for the idle limit,
30 minutes by default, for example while a permission prompt waited).
It then gives, for each agent role, the runs, the hours in each of the
three, and the median and longest run, then the tool time by kind of
call (gate, mutate, golden, poll and so on). Last it gives the seconds
spent in each gate and tool from the event history (see events.py),
which survives the removal of a worktree.

--since DATE (YYYY-MM-DD) leaves out the runs that began earlier. The
command writes nothing.

Exit codes:
    0  the report was written.
    2  a folder that does not exist, or a date that is not one.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from collections.abc import Sequence
import dataclasses
import datetime
import json
from pathlib import Path
import statistics
import sys

from tools.agent_tools import common, events

ROOT = Path(__file__).resolve().parents[2]
EXIT_OK = 0
EXIT_USAGE = 2
IDLE_MINUTES = 30
SECONDS_IN_HOUR = 3600
SECONDS_IN_MINUTE = 60
TOP_KINDS = 3
ENCODING = "utf-8"
PROJECTS = Path.home() / ".claude" / "projects"
GATE = "gate"
KIND_OF = {GATE: GATE, "mutate": "mutate", "golden_one": "golden",
           "sleep": "poll", "tail ": "poll", "make py-": "make"}
TOOL = "tool"
NAME_KEYS = (TOOL, GATE, "rule", "phase")
ASSISTANT = "assistant"
USER = "user"
UNKNOWN = "unknown"
TYPE = "type"
DAY = "%Y-%m-%d"
STAMP = "%Y-%m-%dT%H:%M:%S.%fZ"


@dataclasses.dataclass
class Run:
    """The time of one agent, in seconds.

    Attributes:
        model: Time the agent spent working out its next step.
        tool: Time a tool call was running.
        idle: Time in gaps longer than the idle limit.
        kinds: The tool time by kind of call.
    """

    model: float = 0.0
    tool: float = 0.0
    idle: float = 0.0
    kinds: Counter[str] = dataclasses.field(default_factory=Counter)

    @property
    def active(self) -> float:
        """Give the time the agent worked.

        Returns:
            The model time and the tool time.
        """
        return self.model + self.tool


def _time(record: dict[str, object]) -> datetime.datetime | None:
    # The time of a record, or nothing if it has none.
    text = record.get("timestamp")
    if not isinstance(text, str):
        return None
    try:
        return datetime.datetime.strptime(text, STAMP)
    except ValueError:
        return None


def _blocks(record: dict[str, object]) -> list[dict[str, object]]:
    # The content blocks of a message, or none if it is plain text.
    message = record.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, list):
        return []
    return [block for block in content if isinstance(block, dict)]


def _call_kind(record: dict[str, object]) -> str:
    # The kind of tool a message calls (gate, poll, Read and so on),
    # or an empty string if it calls none.
    if record.get(TYPE) != ASSISTANT:
        return ""
    for block in _blocks(record):
        if block.get(TYPE) == "tool_use":
            return _named(block)
    return ""


def _named(block: dict[str, object]) -> str:
    # The kind of one tool call: a shell command is named by its tool.
    name = str(block.get("name"))
    arguments = block.get("input")
    if name != "Bash" or not isinstance(arguments, dict):
        return name
    command = str(arguments.get("command"))
    found = [kind for word, kind in KIND_OF.items() if word in command]
    return found[0] if found else name


def _add(run: Run, before: dict[str, object],
         after: dict[str, object], idle: datetime.timedelta) -> None:
    # Count the time between two messages in the right part of the run.
    began, ended = _time(before), _time(after)
    if began is None or ended is None:
        return
    seconds = (ended - began).total_seconds()
    kind = _call_kind(before)
    if ended - began > idle:
        run.idle += seconds
    elif kind:
        run.tool += seconds
        run.kinds[kind] += seconds
    else:
        run.model += seconds


def split(records: Sequence[dict[str, object]],
          idle: datetime.timedelta) -> Run:
    """Split the time of one agent into model, tool and idle seconds.

    The time between a message that calls a tool and the reply that
    carries its result is tool time; between a reply and the next
    message of the agent it is model time. A gap longer than `idle` is
    idle time, whatever it lay between.

    Args:
        records: The transcript records, in order.
        idle: The gap that counts as idle.

    Returns:
        The time of the agent.
    """
    run = Run()
    talk = [record for record in records
            if record.get(TYPE) in (ASSISTANT, USER)]
    for before, after in zip(talk, talk[1:], strict=False):
        _add(run, before, after, idle)
    return run


def _role(path: Path) -> str:
    # The agent role of a transcript, from its .meta.json file.
    meta = path.with_suffix(".meta.json")
    try:
        data = json.loads(meta.read_text(encoding=ENCODING))
    except (OSError, ValueError):
        return UNKNOWN
    if not isinstance(data, dict):
        return UNKNOWN
    return str(data.get("agentType", UNKNOWN))


def runs(folder: Path, since: datetime.datetime,
         idle: datetime.timedelta) -> dict[str, list[Run]]:
    """Read every subagent transcript under a folder.

    Args:
        folder: The Claude project folder.
        since: Leave out the runs that began before this time.
        idle: The gap that counts as idle.

    Returns:
        The runs, by agent role.
    """
    found: dict[str, list[Run]] = defaultdict(list)
    for path in sorted(folder.glob("*/subagents/agent-*.jsonl")):
        records = _records(path)
        if _began(records, since):
            found[_role(path)].append(split(records, idle))
    return found


def _records(path: Path) -> list[dict[str, object]]:
    # The records of a transcript; a line that is not one is skipped.
    lines = path.read_text(encoding=ENCODING).splitlines()
    records = [events.record_of(line) for line in lines]
    return [record for record in records if record]


def _began(records: Sequence[dict[str, object]],
           since: datetime.datetime) -> bool:
    # Whether the first record with a time is at or after `since`.
    times = [_time(record) for record in records]
    first = next((when for when in times if when), None)
    return first is not None and first >= since


def _hours(seconds: float) -> str:
    return f"{seconds / SECONDS_IN_HOUR:.1f}"


def roles_table(found: dict[str, list[Run]]) -> list[str]:
    """Write the table of agent roles.

    Args:
        found: The runs, by agent role.

    Returns:
        The lines of the table: the hours in model, tool and idle
        time, and the median and longest active run in minutes.
    """
    lines = [f"{'role':<18}{'runs':>5}{'model h':>9}{'tool h':>8}"
             f"{'idle h':>8}{'median m':>10}{'max m':>7}"]
    for role, parts in sorted(found.items()):
        active = [part.active / SECONDS_IN_MINUTE for part in parts]
        lines.append(
            f"{role:<18}{len(parts):>5}"
            f"{_hours(sum(part.model for part in parts)):>9}"
            f"{_hours(sum(part.tool for part in parts)):>8}"
            f"{_hours(sum(part.idle for part in parts)):>8}"
            f"{statistics.median(active):>10.0f}{max(active):>7.0f}")
    return lines


def kinds_table(found: dict[str, list[Run]]) -> list[str]:
    """Write the tool time by kind of call, for each agent role.

    Args:
        found: The runs, by agent role.

    Returns:
        One line for each role: its longest kinds of call.
    """
    lines = []
    for role, parts in sorted(found.items()):
        kinds: Counter[str] = Counter()
        for part in parts:
            kinds.update(part.kinds)
        top = ", ".join(f"{kind} {_hours(secs)} h"
                        for kind, secs in kinds.most_common(TOP_KINDS))
        lines.append(f"{role:<18}{top}")
    return lines


def _seconds(record: dict[str, object]) -> float | None:
    # The seconds on an end event, or nothing for any other record.
    seconds = record.get("seconds")
    if record.get("event") != events.END:
        return None
    if not isinstance(seconds, (int, float)):
        return None
    return float(seconds)


def history(root: Path) -> list[str]:
    """Write the seconds in each tool and step, from the event history.

    Args:
        root: Any checkout of the repository.

    Returns:
        One line for each tool and step: the count, the total seconds
        and the longest.
    """
    taken: dict[str, list[float]] = defaultdict(list)
    for record in events.read_history(root):
        seconds = _seconds(record)
        if seconds is not None:
            name = " ".join(str(record[key]) for key in NAME_KEYS
                            if key in record)
            taken[name].append(seconds)
    return [f"{name:<36}{len(each):>5} x{sum(each):>9.0f} s"
            f"{max(each):>8.0f} s max"
            for name, each in sorted(taken.items())]


def _since(text: str) -> datetime.datetime:
    try:
        return datetime.datetime.strptime(text, DAY)
    except ValueError as error:
        message = f"not a date (YYYY-MM-DD): {text}"
        raise common.UsageError(message) from error


def _folder(given: str | None) -> Path:
    if given:
        return Path(given)
    return PROJECTS / str(ROOT).replace("/", "-")


def _arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="report", description=__doc__)
    parser.add_argument("--transcripts")
    parser.add_argument("--since", default="1970-01-01")
    parser.add_argument("--idle", type=int, default=IDLE_MINUTES)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line.

    Args:
        argv: The arguments; by default those of the command line.

    Returns:
        The exit code.
    """
    args = _arguments(argv)
    try:
        since = _since(args.since)
        folder = _folder(args.transcripts)
        if not folder.is_dir():
            raise common.UsageError(f"no such folder: {folder}")
    except common.UsageError as error:
        print(error, file=sys.stderr)
        return EXIT_USAGE
    found = runs(folder, since, datetime.timedelta(minutes=args.idle))
    sections = [roles_table(found), kinds_table(found), history(ROOT)]
    print("\n\n".join("\n".join(lines) for lines in sections if lines))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
