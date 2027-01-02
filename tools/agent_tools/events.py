# python-kind: library
"""Keep the build's event log, so that a running step can be seen.

The log is .agent/events.jsonl in the checkout a tool runs in: one JSON
object on each line, appended, never rewritten. An event says which tool
wrote it, what it was doing, the checkout it was judging and the time.
`status` reads the logs of the repository and of its worktrees and shows
what is running and what has stalled. The log says how the build is
going. It is not read by a checker, and no verdict depends on it.

A tool marks a long step with `start` and `end` (`end` carries the
seconds the step took), and a long loop writes `progress` lines. Writing
an event never stops the tool that writes it: a log that cannot be
written is skipped.
"""

from __future__ import annotations

__all__ = ["END", "OFF", "PROGRESS", "STAMP", "START", "STEP", "WAIT", "log",
           "main_of", "now", "parse_time", "path_of", "read",
           "read_history", "record_of", "timed"]

from collections.abc import Iterator
import contextlib
import datetime
import json
import os
from pathlib import Path
import time

ENCODING = "utf-8"
FILE = Path(".agent") / "events.jsonl"
HISTORY = Path(".agent") / "history.jsonl"
GITDIR = "gitdir: "
WORKTREES = "/.git/worktrees/"
START = "start"
END = "end"
PROGRESS = "progress"
STEP = "step"
WAIT = "wait"
STAMP = "%Y-%m-%dT%H:%M:%SZ"
OFF = "AGENT_EVENTS_OFF"


def now() -> str:
    """Give the time for an event.

    Returns:
        The time in UTC, to the second.
    """
    return datetime.datetime.now(datetime.timezone.utc).strftime(STAMP)


def parse_time(text: str) -> datetime.datetime:
    """Read a time written by `now`.

    Args:
        text: The time, in the form of the log.

    Returns:
        The time, in UTC.

    Raises:
        ValueError: The text is not in the form of the log.
    """
    parsed = datetime.datetime.strptime(text, STAMP)
    return parsed.replace(tzinfo=datetime.timezone.utc)


def path_of(root: Path) -> Path:
    """Name the event log of a checkout.

    Args:
        root: The checkout.

    Returns:
        The path of its log.
    """
    return root / FILE


def log(root: Path, tool: str, event: str, **fields: object) -> bool:
    """Append one event to the log of a checkout.

    The tests of the tools set AGENT_EVENTS_OFF, so they write no log.

    Args:
        root: The checkout the tool runs in.
        tool: The tool, such as gate or mutate.
        event: What happened: start, end, progress or step.
        **fields: More facts to record, such as the phase or the result.

    Returns:
        Whether the event was written.
    """
    if os.environ.get(OFF):
        return False
    record = {"time": now(), "tool": tool, "event": event, **fields}
    line = json.dumps(record, sort_keys=True, ensure_ascii=True)
    history = json.dumps({**record, "checkout": root.name},
                         sort_keys=True, ensure_ascii=True)
    _append(main_of(root) / HISTORY, history)
    return _append(path_of(root), line)


def _append(path: Path, line: str) -> bool:
    # Add a line to a file; False if the file cannot be written.
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding=ENCODING) as handle:
            handle.write(line + "\n")
    except OSError:
        return False
    return True


def main_of(root: Path) -> Path:
    """Find the main checkout of the repository a checkout belongs to.

    The history of every checkout is kept there, so that it outlives
    a worktree. In a worktree `.git` is a file that names the folder
    of the worktree inside the main `.git`.

    Args:
        root: A checkout, the main one or a worktree.

    Returns:
        The main checkout, or `root` if it cannot be told.
    """
    marker = root / ".git"
    try:
        text = marker.read_text(encoding=ENCODING) if marker.is_file() else ""
    except OSError:
        return root
    target = text.strip().removeprefix(GITDIR)
    head, found, _rest = target.partition(WORKTREES)
    return Path(head) if found else root


def read_history(root: Path) -> list[dict[str, object]]:
    """Read the history of the main checkout, oldest first.

    Args:
        root: Any checkout of the repository.

    Returns:
        The events of every checkout, each with its `checkout` name.
    """
    path = main_of(root) / HISTORY
    if not path.is_file():
        return []
    found = [
        record_of(line)
        for line in path.read_text(encoding=ENCODING).splitlines()
    ]
    return [record for record in found if record]


@contextlib.contextmanager
def timed(root: Path, tool: str, **fields: object) -> Iterator[None]:
    """Write a start event and, when the step ends, an end event.

    The end event carries the seconds taken, and `ok` false if the step
    raised an error. The error is not caught.

    Args:
        root: The checkout the tool runs in.
        tool: The tool.
        **fields: Facts recorded on both events, such as the gate name.

    Yields:
        Nothing: the step runs inside the block.
    """
    log(root, tool, START, **fields)
    began = time.monotonic()
    ok = False
    try:
        yield
        ok = True
    finally:
        seconds = round(time.monotonic() - began, 1)
        log(root, tool, END, seconds=seconds, ok=ok, **fields)


def read(root: Path) -> list[dict[str, object]]:
    """Read the events of a checkout, oldest first.

    A line that is not a JSON object is skipped.

    Args:
        root: The checkout.

    Returns:
        The events, in the order they were written.
    """
    path = path_of(root)
    if not path.is_file():
        return []
    found = [
        record_of(line)
        for line in path.read_text(encoding=ENCODING).splitlines()
    ]
    return [record for record in found if record]


def record_of(line: str) -> dict[str, object]:
    """Read one line of a log or of a transcript.

    Args:
        line: A line of JSON.

    Returns:
        The record on the line, or nothing if it is not a record.
    """
    try:
        record = json.loads(line)
    except ValueError:
        return {}
    return record if isinstance(record, dict) else {}
