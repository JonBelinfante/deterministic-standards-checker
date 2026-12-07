#!/usr/bin/env python3
# python-kind: script
"""Convert scripts to import `runtime.sh`, or refresh their blocks.

Usage:
    python3 -B -m tools.use_runtime FILE...
    python3 -B -m tools.use_runtime --check FILE...
    python3 -B -m tools.use_runtime --refresh [--check] FILE...

The first form rewrites each file in place. A script that carries the
standard's own functions is converted to one that imports `runtime.sh`
(decision 023). With `--check` the tool says what would change, and
changes nothing. This is a convenience for migration. It is not part of
the checker, and it judges nothing: run the checker on the result.

The tool only removes a function or a declaration that is exactly the
text of the standard, so a script that changed one keeps it, and the
checker then reports it. It then adds `SCRIPT_DIR` and the import, and
prunes `# Requires:`. A command that only the removed functions ran
(`date`, `mktemp`, `rm`) leaves the list unless the script runs it
itself. Run it from `bash/`. A small script is left as it is: it keeps
its own `log` and `die`.

`--refresh` is for a new standard version (decision 024). It replaces a
function that is exactly the text an earlier version had
(`tools/runtime_history.py`) with the current reference text. It also
replaces a copy of `runtime.sh` that is exactly an earlier version with
the current file. A block that the author edited is left as it is, and
the checker then reports it.

Exit codes:
    0  every file was handled.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

from bashcheck.blocks import canonical_lines
from bashcheck.libraries import RUNTIME_FUNCTIONS
from tools import runtime_refresh
from tools.runtime_blocks import (
    ENCODING, NEWLINE, REQUIRES, REQUIRE_CALL, RUNTIME_FILE,
    SCRIPT_NAME_LINE, WORD, code_of, find_function,
)

EXIT_OK = 0
DECLARATIONS = (
    "declare RUN_LOG=''",
    "declare -a CLEANUP_PATHS=()",
    "readonly INTEGER_PATTERN='^[0-9]+$'",
    'readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"',
)
SCRIPT_DIR_LINE = 'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"'
IMPORT_LINE = 'source "${SCRIPT_DIR}runtime.sh"'
HELD_BACK = ("date", "id", "mktemp", "mv", "rm")
EXTRA_LINES = re.compile(r"\n{3,}")
SMALL_LOG = re.compile(r"^log\(\) \{\n.*?^\}\n", re.DOTALL | re.MULTILINE)


def remove_function(text: str, name: str) -> str | None:
    """Remove a function that is exactly the text of the standard.

    Args:
        text: The script.
        name: The name of the function.

    Returns:
        The script without the function and the comment above it, or
        None when the function is not there or is not the standard's.
    """
    where = find_function(text, name)
    if where is None:
        return None
    if code_of(text[where.start:where.end]) != canonical_lines(name):
        return None
    return text[:where.start] + text[where.end:]


def strip_comments(text: str) -> str:
    """Take the comment lines out of a text.

    Args:
        text: The text.

    Returns:
        The lines that are not comments.
    """
    lines = text.split(NEWLINE)
    return NEWLINE.join(line for line in lines
                        if not line.lstrip().startswith("#"))


def requires_after(text: str) -> str:
    """Prune the commands that only the removed functions ran.

    The `# Requires:` line and the `require_commands` call that repeats
    it lose a command that the script does not run itself.

    Args:
        text: The script.

    Returns:
        The script with the lists pruned.
    """
    found = REQUIRES.search(text)
    if found is None:
        return text
    own = strip_comments(REQUIRE_CALL.sub("", text[found.end():]))
    used = set(WORD.findall(own))
    kept = [command for command in found["commands"].split()
            if command not in HELD_BACK or command in used]
    listed = " ".join(kept) or "none"
    text = (text[:found.start()] + "# Requires: " + listed
            + text[found.end():])
    call = "" if listed == "none" else " " + listed
    return REQUIRE_CALL.sub(lambda match: match["head"] + call, text)


def import_after_constants(text: str) -> str:
    """Put the import line after the constants (STX-001).

    Args:
        text: The script.

    Returns:
        The script with the import after the run of constants that
        starts at `SCRIPT_NAME`, and after a blank line.
    """
    lines = text.split(NEWLINE)
    end = lines.index(SCRIPT_NAME_LINE) + 1
    while end < len(lines) and lines[end].startswith(
            ("readonly ", "declare ")):
        end += 1
    return NEWLINE.join(lines[:end] + ["", IMPORT_LINE] + lines[end:])


def not_converted(text: str) -> str | None:
    """Say why a script is left as it is.

    Args:
        text: The script.

    Returns:
        The reason, or None when the script is converted.
    """
    if "script-kind: library" in text:
        return "a library"
    small = SMALL_LOG.search(text)
    if small is not None and code_of(small.group(0)) == canonical_lines(
            "log.small"):
        return "a small script keeps its own log and die"
    if RUNTIME_FILE in text:
        return "already imports runtime.sh"
    return None


def remove_functions(text: str) -> tuple[str, list[str]]:
    """Remove every function that is exactly the standard's.

    Args:
        text: The script.

    Returns:
        The script, and the names of the functions removed.
    """
    removed = []
    for name in RUNTIME_FUNCTIONS:
        changed = remove_function(text, name)
        if changed is not None:
            text = changed
            removed.append(name)
    return text, removed


def remove_declarations(text: str) -> tuple[str, list[str]]:
    """Remove the declarations that the runtime library makes.

    Args:
        text: The script.

    Returns:
        The script, and the lines removed.
    """
    kept: list[str] = []
    removed: list[str] = []
    for line in text.split(NEWLINE):
        target = removed if line in DECLARATIONS else kept
        target.append(line)
    return NEWLINE.join(kept), removed


def convert(text: str) -> tuple[str | None, list[str] | str]:
    """Convert a script to one that imports `runtime.sh`.

    Args:
        text: The script.

    Returns:
        The new text and what was removed, or None and the reason why
        the script is not converted.
    """
    reason = not_converted(text)
    if reason is not None:
        return None, reason
    text, removed = remove_functions(text)
    if not removed:
        return None, "none of the standard's functions found"
    text, declared = remove_declarations(text)
    removed += declared
    if SCRIPT_NAME_LINE not in text:
        return None, "no SCRIPT_NAME constant"
    text = text.replace(
        SCRIPT_NAME_LINE, SCRIPT_NAME_LINE + NEWLINE + SCRIPT_DIR_LINE, 1)
    text = EXTRA_LINES.sub("\n\n", import_after_constants(text))
    return requires_after(text), removed


def write_file(path: str, text: str, *, check: bool) -> None:
    """Write a file in place, unless this is only a check.

    Args:
        path: The file.
        text: The new text.
        check: Whether to change nothing.
    """
    if not check:
        with Path(path).open(
                "w", encoding=ENCODING, newline=NEWLINE) as handle:
            handle.write(text)


def refresh_file(path: str, text: str, *, check: bool) -> None:
    """Bring the blocks of one file up to date.

    Args:
        path: The file.
        text: Its text.
        check: Whether to change nothing.
    """
    new, what = runtime_refresh.refresh(text, path)
    if not what:
        print(f"{path}: not changed (nothing of an earlier version "
              "found)")
        return
    verb = "would refresh" if check else "refreshed"
    print(f"{path}: {verb} {', '.join(what)}")
    write_file(path, new, check=check)


def convert_file(path: str, text: str, *, check: bool) -> None:
    """Convert one file to import `runtime.sh`.

    Args:
        path: The file.
        text: Its text.
        check: Whether to change nothing.
    """
    new, what = convert(text)
    if new is None:
        print(f"{path}: not changed ({what})")
        return
    verb = "would remove" if check else "removed"
    print(f"{path}: {verb} {len(what)} blocks; run the checker on it")
    write_file(path, new, check=check)


def main() -> int:
    """Convert or refresh the files that the command line names.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="use_runtime")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("files", nargs="+")
    arguments = parser.parse_args()
    handle = refresh_file if arguments.refresh else convert_file
    for path in arguments.files:
        text = Path(path).read_text(encoding=ENCODING)
        handle(path, text, check=arguments.check)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
