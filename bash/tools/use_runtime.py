"""Convert a script that carries the standard's own functions to one that imports `runtime.sh` (decision 023).

    python3 -B -m tools.use_runtime FILE...                   rewrite each file in place
    python3 -B -m tools.use_runtime --check FILE...           say what would change, change nothing
    python3 -B -m tools.use_runtime --refresh [--check] FILE...  bring blocks of an earlier version up to date

This is a convenience for migration, not part of the checker, and it judges nothing: run the checker on the result.
It only removes a function or a declaration that is exactly the standard's text, so a script that changed one keeps
it (and the checker then reports it). It then adds `SCRIPT_DIR` and the import, and prunes `# Requires:`: a command
that only the removed functions ran (`date`, `mktemp`, `rm`) leaves the list unless the script runs it itself.
Run from the bash/ folder. A small script is left as it is: it keeps its own `log` and `die`.

`--refresh` is for a new standard version (decision 024). It replaces a function that is exactly the text an earlier
version had (`tools/runtime_history.py`) with the current reference text, and a copy of `runtime.sh` that is exactly
an earlier version with the current file. A block the author edited is left as it is, and the checker then reports it.
"""
import argparse
import os
import re
import sys

BASH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASH_DIR)

from bashcheck.blocks import canonical_lines  # noqa: E402
from bashcheck.libraries import RUNTIME_FUNCTIONS  # noqa: E402
from tools.runtime_history import KNOWN  # noqa: E402

DECLARATIONS = ("declare RUN_LOG=''", "declare -a CLEANUP_PATHS=()", "readonly INTEGER_PATTERN='^[0-9]+$'",
                'readonly RUN_LOG_DIR="${RUN_LOG_DIR:-${TMPDIR:-/tmp}}"')
SCRIPT_DIR_LINE = 'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"'
IMPORT_LINE = 'source "${SCRIPT_DIR}runtime.sh"'
SCRIPT_NAME_LINE = 'readonly SCRIPT_NAME="${0##*/}"'


def code_of(text: str) -> list:
    """The non-comment, non-blank lines of a block, trimmed, as the checker compares them."""
    return [line.strip() for line in text.split("\n") if line.strip() and not line.strip().startswith("#")]


def remove_function(text: str, name: str):
    """The text without the function `name` and the comment above it, when it is exactly the standard's; else None."""
    pattern = re.compile(r"(?:^#[^\n]*\n)*^" + name + r"\(\) \{\n.*?^\}\n\n?", re.S | re.M)
    match = pattern.search(text)
    if match is None or code_of(match.group(0)) != canonical_lines(name):
        return None
    return text[: match.start()] + text[match.end():]


def requires_after(text: str, removed: list) -> str:
    """The `# Requires:` line, and the `require_commands` call that repeats it, without the commands only the removed
    functions ran."""
    match = re.search(r"^# Requires: (.*)$", text, re.M)
    if match is None:
        return text
    call = re.compile(r"^(  require_commands)[^\n]*$", re.M)
    own = call.sub("", text[match.end():])
    kept = []
    for command in match.group(1).split():
        used = re.search(r"(?<![\w-])" + re.escape(command) + r"(?![\w-])", strip_comments(own)) is not None
        if used or command not in ("date", "id", "mktemp", "mv", "rm"):
            kept.append(command)
    listed = " ".join(kept) or "none"
    text = text[: match.start()] + "# Requires: " + listed + text[match.end():]
    return call.sub(lambda m: m.group(1) + ("" if listed == "none" else " " + listed), text)


def strip_comments(text: str) -> str:
    return "\n".join(line for line in text.split("\n") if not line.lstrip().startswith("#"))


def convert(text: str):
    """(new text, list of what was removed), or (None, reason) when the script is not converted."""
    reason = _not_converted(text)
    if reason is not None:
        return None, reason
    text, removed = _remove_functions(text)
    if not removed:
        return None, "none of the standard's functions found"
    text, declared = _remove_declarations(text)
    removed += declared
    if SCRIPT_NAME_LINE not in text:
        return None, "no SCRIPT_NAME constant"
    text = text.replace(SCRIPT_NAME_LINE, SCRIPT_NAME_LINE + "\n" + SCRIPT_DIR_LINE, 1)
    text = import_after_constants(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return requires_after(text, removed), removed


def _not_converted(text: str):
    """Why a script is left as it is, or None."""
    if "script-kind: library" in text:
        return "a library"
    small = re.search(r"^log\(\) \{\n.*?^\}\n", text, re.S | re.M)
    if small is not None and code_of(small.group(0)) == canonical_lines("log.small"):
        return "a small script keeps its own log and die"
    if "runtime.sh" in text:
        return "already imports runtime.sh"
    return None


def _remove_functions(text: str) -> tuple:
    removed = []
    for name in RUNTIME_FUNCTIONS:
        changed = remove_function(text, name)
        if changed is not None:
            text = changed
            removed.append(name)
    return text, removed


def _remove_declarations(text: str) -> tuple:
    """(the text without the declarations the runtime library makes, the lines removed)."""
    kept, removed = [], []
    for line in text.split("\n"):
        (removed if line in DECLARATIONS else kept).append(line)
    return "\n".join(kept), removed


CANONICAL_DIRECTORY = os.path.join(BASH_DIR, "standard", "bash", "canonical")


def reference_text(name: str) -> str:
    """The reference text of a block, as the standard shows it, without its first line (a note that it is a reference)."""
    with open(os.path.join(CANONICAL_DIRECTORY, name + ".sh"), encoding="utf-8") as f:
        lines = f.read().split("\n")
    return "\n".join(lines[1:] if lines[0].startswith("# Reference text") else lines).strip("\n") + "\n"


def current_blocks() -> dict:
    """name -> (code lines, reference text) of every block `--refresh` can bring up to date, as the checker has them now."""
    return {name: (tuple(canonical_lines(name)), reference_text(name)) for name in (*RUNTIME_FUNCTIONS, "runtime")}


# A function that a refreshed function now calls: put just before it when the file does not have it yet.
COMPANIONS = {"cleanup": ("end_run_log",)}
# Commands a refreshed function now runs, to be added to `# Requires:` and the `require_commands` call that repeats it.
ADDED_COMMANDS = {"start_run_log": ("id", "mv")}
# Functions that follow `cleanup` in a script that carries its own blocks, and the call that installs the signal traps (decision 024).
AFTER_CLEANUP = ("on_signal", "trap_signals")
SIGNAL_CALL = "trap_signals"
# The call to start_run_log, which passes the script's arguments from decision 024 on.
START_CALL = re.compile(r"^(\s*)start_run_log$", re.M)


def older_forms(name: str) -> set:
    return {tuple(blocks[name]) for blocks in KNOWN.values() if name in blocks}


def refresh(text: str, path: str, current: dict = None):
    """(new text, names refreshed): each function that is exactly an earlier version's, and the whole file when it is a
    copy of runtime.sh that is exactly an earlier version's, replaced by the current text."""
    current = current if current is not None else current_blocks()
    if os.path.basename(path) == "runtime.sh":
        return _refresh_runtime(text, current)
    text, refreshed = _refresh_functions(text, current)
    return _add_late_parts(text, current, refreshed)


def _refresh_runtime(text: str, current: dict):
    lines, reference = current["runtime"]
    if tuple(code_of(text)) in older_forms("runtime") - {lines}:
        return reference, ["runtime"]
    return text, []


def _refresh_functions(text: str, current: dict):
    """Each of the standard's functions that is exactly an earlier version's, replaced by the current one."""
    refreshed = []
    for name in RUNTIME_FUNCTIONS:
        lines, reference = current[name]
        pattern = re.compile(r"(?:^#[^\n]*\n)*^" + name + r"\(\) \{\n.*?^\}\n", re.S | re.M)
        match = pattern.search(text)
        if match is not None and tuple(code_of(match.group(0))) in older_forms(name) - {lines}:
            added = "".join(current[c][1] + "\n" for c in COMPANIONS.get(name, ()) if not defines(text, c))
            text = text[: match.start()] + added + reference + text[match.end():]
            text = add_commands(text, ADDED_COMMANDS.get(name, ()))
            refreshed.append(name)
    return text, refreshed


def _add_late_parts(text: str, current: dict, refreshed: list):
    """The `start_run_log` call, the signal functions and the `trap_signals` call that later versions added."""
    called = START_CALL.sub(r'\1start_run_log "$@"', text)
    if called != text:
        text, refreshed = called, refreshed + ["start_run_log call"]
    added = add_signal_functions(text, current)
    if added != text:
        text, refreshed = added, refreshed + ["signal functions"]
    called = add_signal_call(text)
    if called != text:
        text, refreshed = called, refreshed + ["trap_signals call"]
    return text, refreshed


def add_signal_functions(text: str, current: dict) -> str:
    """A script that carries its own `cleanup` also carries `on_signal` and `trap_signals`, just after it."""
    if not defines(text, "cleanup") or "runtime.sh" in text:
        return text
    missing = [name for name in AFTER_CLEANUP if not defines(text, name)]
    match = re.search(r"^cleanup\(\) \{\n.*?^\}\n", text, re.S | re.M)
    if not missing or match is None:
        return text
    return text[: match.end()] + "".join("\n" + current[name][1] for name in missing) + text[match.end():]


def add_signal_call(text: str) -> str:
    """The call `trap_signals` straight after `trap cleanup EXIT`, when the script has that trap and no such call."""
    if re.search(r"^" + SIGNAL_CALL + r"$", text, re.M):
        return text
    return re.sub(r"^(trap cleanup EXIT)$", r"\1\n\n" + SIGNAL_CALL, text, count=1, flags=re.M)


def add_commands(text: str, commands: tuple) -> str:
    """`# Requires:` and the `require_commands` call with these commands added, in alphabetical (byte) order."""
    match = re.search(r"^# Requires: (.*)$", text, re.M)
    if match is None or not commands:
        return text
    listed = sorted(set(match.group(1).split()) | set(commands) - {"none"})
    if listed == match.group(1).split():
        return text
    text = text[: match.start()] + "# Requires: " + " ".join(listed) + text[match.end():]
    return re.sub(r"^(  require_commands)[^\n]*$", lambda m: m.group(1) + " " + " ".join(listed), text, flags=re.M)


def defines(text: str, name: str) -> bool:
    return re.search(r"^" + name + r"\(\) \{", text, re.M) is not None


def import_after_constants(text: str) -> str:
    """The text with the import line after the run of constants that starts at `SCRIPT_NAME` (STX-001), after a blank line."""
    lines = text.split("\n")
    at = lines.index(SCRIPT_NAME_LINE)
    end = at + 1
    while end < len(lines) and lines[end].startswith(("readonly ", "declare ")):
        end += 1
    return "\n".join(lines[:end] + ["", IMPORT_LINE] + lines[end:])


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="use_runtime", description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args(argv)
    for path in args.files:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        (_refresh_file if args.refresh else _convert_file)(path, text, args.check)
    return 0


def _refresh_file(path: str, text: str, check: bool) -> None:
    new, what = refresh(text, path)
    if not what:
        print(f"{path}: not changed (nothing of an earlier version found)")
        return
    print(f"{path}: {'would refresh' if check else 'refreshed'} {', '.join(what)}")
    _write(path, new, check)


def _convert_file(path: str, text: str, check: bool) -> None:
    new, what = convert(text)
    if new is None:
        print(f"{path}: not changed ({what})")
        return
    print(f"{path}: {'would remove' if check else 'removed'} {len(what)} blocks; run the checker on it")
    _write(path, new, check)


def _write(path: str, text: str, check: bool) -> None:
    if not check:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
