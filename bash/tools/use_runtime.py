"""Convert a script that carries the standard's own functions to one that imports `runtime.sh` (decision 023).

    python3 -B -m tools.use_runtime FILE...          rewrite each file in place
    python3 -B -m tools.use_runtime --check FILE...  say what would change, change nothing

This is a convenience for migration, not part of the checker, and it judges nothing: run the checker on the result.
It only removes a function or a declaration that is exactly the standard's text, so a script that changed one keeps
it (and the checker then reports it). It then adds `SCRIPT_DIR` and the import, and prunes `# Requires:`: a command
that only the removed functions ran (`date`, `mktemp`, `rm`) leaves the list unless the script runs it itself.
Run from the bash/ folder. A small script is left as it is: it keeps its own `log` and `die`.
"""
import argparse
import os
import re
import sys

BASH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASH_DIR)

from bashcheck.blocks import canonical_lines  # noqa: E402
from bashcheck.libraries import RUNTIME_FUNCTIONS  # noqa: E402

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
        if used or command not in ("date", "mktemp", "rm"):
            kept.append(command)
    listed = " ".join(kept) or "none"
    text = text[: match.start()] + "# Requires: " + listed + text[match.end():]
    return call.sub(lambda m: m.group(1) + ("" if listed == "none" else " " + listed), text)


def strip_comments(text: str) -> str:
    return "\n".join(line for line in text.split("\n") if not line.lstrip().startswith("#"))


def convert(text: str):
    """(new text, list of what was removed), or (None, reason) when the script is not converted."""
    if "script-kind: library" in text:
        return None, "a library"
    small = re.search(r"^log\(\) \{\n.*?^\}\n", text, re.S | re.M)
    if small is not None and code_of(small.group(0)) == canonical_lines("log.small"):
        return None, "a small script keeps its own log and die"
    if "runtime.sh" in text:
        return None, "already imports runtime.sh"
    removed = []
    for name in RUNTIME_FUNCTIONS:
        changed = remove_function(text, name)
        if changed is not None:
            text = changed
            removed.append(name)
    if not removed:
        return None, "none of the standard's functions found"
    lines = text.split("\n")
    kept = []
    for line in lines:
        if line in DECLARATIONS:
            removed.append(line)
        else:
            kept.append(line)
    text = "\n".join(kept)
    if SCRIPT_NAME_LINE not in text:
        return None, "no SCRIPT_NAME constant"
    text = text.replace(SCRIPT_NAME_LINE, SCRIPT_NAME_LINE + "\n" + SCRIPT_DIR_LINE + "\n\n" + IMPORT_LINE, 1)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return requires_after(text, removed), removed


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="use_runtime", description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args(argv)
    status = 0
    for path in args.files:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        new, what = convert(text)
        if new is None:
            print(f"{path}: not changed ({what})")
            continue
        print(f"{path}: {'would remove' if args.check else 'removed'} {len(what)} blocks; run the checker on it")
        if not args.check:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(new)
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
