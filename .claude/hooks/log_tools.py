#!/usr/bin/env python3
# python-kind: script
"""Log the commands an agent runs, for takeback to check.

Usage:
    python3 -B .claude/hooks/log_tools.py < call.json

This is a Claude Code PostToolUse and PostToolUseFailure hook on Bash.
It appends one JSON line for each command that runs a repository tool
(`tools.agent_tools.`, `make`, or `unittest`) to
.agent/progress/tools.log in the worktree the call was made in, with
whether the command succeeded. It never blocks a call: it exits 0 even
when it cannot write, because a log that fails must not stop the work.

Exit codes:
    0  always.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ENCODING = "utf-8"
LOG = Path(".agent") / "progress" / "tools.log"
FAILED = "PostToolUseFailure"
WORTH = re.compile(
    r"""
    tools\.agent_tools\.
    | \bmake\b
    | \bunittest\b
    """,
    re.VERBOSE,
)
INSIDE = 3  # the .claude, worktrees and NAME parts of a path
WORKTREES = (".claude", "worktrees")


def tree_of(cwd: Path) -> Path:
    """Find the worktree that holds a folder.

    Args:
        cwd: The folder a call was made in.

    Returns:
        The worktree, or the folder itself.
    """
    # The worktree that holds cwd, or cwd itself.
    parts = cwd.parts
    for index in range(len(parts) - INSIDE + 1):
        if parts[index:index + 2] == WORKTREES:
            return Path(*parts[:index + INSIDE])
    return cwd


def entry(call: dict[str, object]) -> tuple[Path, str] | None:
    """Make the log line for a call.

    Args:
        call: The hook's input.

    Returns:
        The log file and the line, or nothing if the call is not worth
        logging.
    """
    given = call.get("tool_input")
    command = given.get("command") if isinstance(given, dict) else None
    if call.get("tool_name") != "Bash" or not isinstance(command, str):
        return None
    if not WORTH.search(command):
        return None
    ok = call.get("hook_event_name") != FAILED
    line = json.dumps({"ok": ok, "command": command}, sort_keys=True)
    return tree_of(Path(str(call.get("cwd", ".")))) / LOG, line


def main() -> int:
    """Log the call on standard input.

    Returns:
        0, whatever happens.
    """
    try:
        found = entry(json.loads(sys.stdin.read()))
        if found:
            found[0].parent.mkdir(parents=True, exist_ok=True)
            with found[0].open("a", encoding=ENCODING) as handle:
                handle.write(found[1] + "\n")
    except (OSError, ValueError, TypeError, AttributeError):
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
