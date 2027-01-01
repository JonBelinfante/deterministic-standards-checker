#!/usr/bin/env python3
# python-kind: script
"""Write each command, change and wait of an agent to the event log.

Usage:
    python3 -B .claude/hooks/call_trace.py < call.json

This is a Claude Code hook for PreToolUse, PostToolUse,
PostToolUseFailure and Notification. It runs for the main session
and for every agent, so that a person can see, with `status`, what
is run now, for how long, and whether Claude waits for a permission.
Before a `Bash`, `Write`, `Edit`, `Task` or `Agent` call it writes
a `start` event, after it an `end` event with the seconds and whether
it succeeded, and a notification (a permission prompt, for example)
becomes a `wait` event. The events go to `.agent/events.jsonl` of
the worktree the call was made in, and to the history of the main
checkout.

It never blocks a call and never reads one: it exits 0 even when it
cannot write, because a log that fails must not stop the work.

Exit codes:
    0  always.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
from types import ModuleType

REPOSITORY = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TOOL = "claude"
WATCHED = ("Bash", "Write", "Edit", "Task", "Agent")
BEFORE = "PreToolUse"
NOTIFICATION = "Notification"
WIDTH = 100
ID = "id"
WHAT = "what"


def _read(path: Path) -> ModuleType:
    # A module read from its file, so that nothing changes sys.path.
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load() -> tuple[ModuleType, ModuleType]:
    return (_read(HERE / "log_tools.py"),
            _read(REPOSITORY / "tools" / "agent_tools" / "events.py"))


def _what(name: str, given: object) -> str:
    # A short line that says what the call does.
    if not isinstance(given, dict):
        return name
    for key in ("command", "file_path", "description", "prompt"):
        text = given.get(key)
        if isinstance(text, str) and text:
            first = text.splitlines()[0]
            return f"{name}: {first[:WIDTH]}"
    return name


def _started(events: ModuleType, root: Path, identity: str) -> float:
    # The seconds since the start event of this call, or 0.
    for record in reversed(events.read(root)[-200:]):
        if record.get(ID) == identity and record.get("event") == events.START:
            began = events.parse_time(str(record["time"]))
            return max(0.0, (events.parse_time(events.now()) - began)
                       .total_seconds())
    return 0.0


def _who(call: dict[str, object]) -> dict[str, object]:
    agent = call.get("agent_type")
    return {"agent": agent} if isinstance(agent, str) else {}


def record(call: dict[str, object]) -> None:
    """Write the event for one hook call.

    Args:
        call: The hook's input.
    """
    log_tools, events = _load()
    root = log_tools.tree_of(Path(str(call.get("cwd", "."))))
    kind = call.get("hook_event_name")
    if kind == NOTIFICATION:
        events.log(root, TOOL, "wait", message=str(call.get("message", "")),
                   **_who(call))
        return
    name = str(call.get("tool_name", ""))
    if name not in WATCHED:
        return
    facts = {ID: str(call.get("tool_use_id", "")),
             WHAT: _what(name, call.get("tool_input")), **_who(call)}
    if kind == BEFORE:
        events.log(root, TOOL, events.START, **facts)
        return
    ok = kind != log_tools.FAILED
    seconds = round(_started(events, root, facts[ID]), 1)
    events.log(root, TOOL, events.END, seconds=seconds, ok=ok, **facts)


def main() -> int:
    """Trace the call on standard input.

    Returns:
        0, whatever happens.
    """
    try:
        record(json.loads(sys.stdin.read()))
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
