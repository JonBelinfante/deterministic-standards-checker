# python-kind: library
"""Bring the blocks of a script up to the current standard text."""

from __future__ import annotations

__all__ = ["add_commands", "add_signal_call", "add_signal_functions",
           "refresh"]

from pathlib import Path
import re

from bashcheck.libraries import RUNTIME_FUNCTIONS
from tools.runtime_blocks import (
    ADDED_COMMANDS, COMPANIONS, NEWLINE, REQUIRES, REQUIRE_CALL, RUNTIME,
    RUNTIME_FILE, code_of, current_blocks, defines, find_function,
    older_forms,
)

# Functions that follow `cleanup` in a script that carries its own
# blocks, and the call that installs the signal traps (decision 024).
AFTER_CLEANUP = ("on_signal", "trap_signals")
SIGNAL_CALL = "trap_signals"
SPACE = " "
TRAP_TEXT = "trap cleanup EXIT"
# The call to start_run_log, which passes the arguments of the script
# from decision 024 on.
START_CALL = re.compile(r"^(?P<indent>\s*)start_run_log$", re.MULTILINE)
TRAP_LINE = re.compile(r"^trap cleanup EXIT$", re.MULTILINE)
SIGNAL_LINE = re.compile(r"^trap_signals$", re.MULTILINE)
CLEANUP_BLOCK = re.compile(
    r"^cleanup\(\) \{\n.*?^\}\n", re.DOTALL | re.MULTILINE)
START_WITH_ARGUMENTS = r'\g<indent>start_run_log "$@"'


def add_commands(text: str, commands: tuple[str, ...]) -> str:
    """Add commands to the lists of the commands that a script needs.

    Both `# Requires:` and the `require_commands` call that repeats it
    get the commands, in alphabetical (byte) order.

    Args:
        text: The script.
        commands: The commands to add.

    Returns:
        The script with the commands added.
    """
    found = REQUIRES.search(text)
    if found is None or not commands:
        return text
    old = found["commands"].split()
    listed = sorted(set(old) | set(commands) - {"none"})
    if listed == old:
        return text
    joined = SPACE.join(listed)
    text = (text[:found.start()] + "# Requires: " + joined
            + text[found.end():])
    return REQUIRE_CALL.sub(
        lambda match: match["head"] + SPACE + joined, text)


def add_signal_functions(
        text: str, current: dict[str, tuple[tuple[str, ...], str]]) -> str:
    """Add the signal functions that a script lacks, after `cleanup`.

    A script that carries its own `cleanup` also carries `on_signal` and
    `trap_signals`.

    Args:
        text: The script.
        current: The current blocks.

    Returns:
        The script with the missing functions added.
    """
    if not defines(text, "cleanup") or RUNTIME_FILE in text:
        return text
    missing = [name for name in AFTER_CLEANUP if not defines(text, name)]
    found = CLEANUP_BLOCK.search(text)
    if not missing or found is None:
        return text
    added = "".join(NEWLINE + current[name][1] for name in missing)
    return text[:found.end()] + added + text[found.end():]


def add_signal_call(text: str) -> str:
    """Add the call that installs the signal traps.

    Args:
        text: The script.

    Returns:
        The script with the call straight after `trap cleanup EXIT`,
        when it has that trap and no such call.
    """
    if SIGNAL_LINE.search(text):
        return text
    return TRAP_LINE.sub(f"{TRAP_TEXT}\n\n{SIGNAL_CALL}", text, count=1)


def refresh_runtime(
        text: str, current: dict[str, tuple[tuple[str, ...], str]]
) -> tuple[str, list[str]]:
    """Replace a copy of `runtime.sh` that is an earlier version.

    Args:
        text: The file.
        current: The current blocks.

    Returns:
        The current file and `runtime`, or the text and nothing.
    """
    lines, reference = current[RUNTIME]
    if tuple(code_of(text)) in older_forms(RUNTIME) - {lines}:
        return reference, [RUNTIME]
    return text, []


def refresh_one(text: str, name: str,
                current: dict[str, tuple[tuple[str, ...], str]]
                ) -> str | None:
    """Replace one function that is exactly an earlier version's.

    Args:
        text: The script.
        name: The name of the function.
        current: The current blocks.

    Returns:
        The new script, or None when the function is not there, is the
        current text, or was edited.
    """
    lines, reference = current[name]
    where = find_function(text, name)
    if where is None:
        return None
    earlier = older_forms(name) - {lines}
    if tuple(code_of(text[where.start:where.closed])) not in earlier:
        return None
    added = "".join(current[companion][1] + NEWLINE
                    for companion in COMPANIONS.get(name, ())
                    if not defines(text, companion))
    text = text[:where.start] + added + reference + text[where.closed:]
    return add_commands(text, ADDED_COMMANDS.get(name, ()))


def refresh_functions(
        text: str, current: dict[str, tuple[tuple[str, ...], str]]
) -> tuple[str, list[str]]:
    """Replace each function that is exactly an earlier version's.

    Args:
        text: The script.
        current: The current blocks.

    Returns:
        The script, and the names of the functions replaced.
    """
    refreshed = []
    for name in RUNTIME_FUNCTIONS:
        changed = refresh_one(text, name, current)
        if changed is not None:
            text = changed
            refreshed.append(name)
    return text, refreshed


def add_late_parts(
        text: str, current: dict[str, tuple[tuple[str, ...], str]],
        refreshed: list[str]) -> tuple[str, list[str]]:
    """Add what later versions added to a script.

    These are the `start_run_log` call, the signal functions and the
    `trap_signals` call.

    Args:
        text: The script.
        current: The current blocks.
        refreshed: What has been refreshed so far.

    Returns:
        The script, and what has been refreshed.
    """
    steps = (
        ("start_run_log call",
         lambda body: START_CALL.sub(START_WITH_ARGUMENTS, body)),
        ("signal functions",
         lambda body: add_signal_functions(body, current)),
        ("trap_signals call", add_signal_call),
    )
    for label, step in steps:
        changed = step(text)
        if changed != text:
            text, refreshed = changed, [*refreshed, label]
    return text, refreshed


def refresh(
        text: str, path: str,
        current: dict[str, tuple[tuple[str, ...], str]] | None = None
) -> tuple[str, list[str]]:
    """Bring a script up to the current text of the standard.

    Each function that is exactly an earlier version's is replaced, and
    so is a whole copy of `runtime.sh` that is exactly an earlier
    version's.

    Args:
        text: The script.
        path: The path of the file, which says whether it is
            `runtime.sh`.
        current: The current blocks, or None to read them.

    Returns:
        The new text, and the names refreshed.
    """
    current = current if current is not None else current_blocks()
    if Path(path).name == RUNTIME_FILE:
        return refresh_runtime(text, current)
    text, refreshed = refresh_functions(text, current)
    return add_late_parts(text, current, refreshed)
