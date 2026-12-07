#!/usr/bin/env python3
# python-kind: script
"""Run the bundled Bash checker after checking its SHA-256.

This is decision 019.

Usage:
    check.py [--root DIR] [--plan] FILE...
        JSON verdict (or, with --plan, the findings grouped by stage and
        rule).
    check.py --hook
        read a tool-call record on stdin; check a written .sh file when
        BASHCHECK_HOOK=1.
    check.py --verify SHA256
        compare bashcheck.pyz with the checksum published in the GitHub
        Release notes.

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage error.
    3  an internal error, a missing or altered checker file, or no
       verdict within 600 seconds.

The checker's output is passed through unchanged, so the bytes equal the
command line's. --plan and --hook only regroup or select; they add no
rule. The exit codes are the checker's. The digest is written into this
file at build time and must also match the checksum file beside the
checker, so replacing the checker takes two changes. This catches damage
and a careless swap; it is not protection against someone who can
rewrite this whole folder (decision 019).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


def _lexical_absolute(name: str) -> str:
    """Make a path absolute and drop each `..` with the part before it.

    It works on the text alone: no link is followed.

    Args:
        name: A path.

    Returns:
        The absolute path.
    """
    path = Path(name).absolute()
    kept: list[str] = []
    for part in path.parts[1:]:
        if part != "..":
            kept.append(part)
        elif kept:
            kept.pop()
    return str(Path(path.anchor, *kept))


HERE = str(Path(_lexical_absolute(__file__)).parent)
CHECKER = str(Path(HERE, "bashcheck.pyz"))
STAGES = str(Path(HERE).parent / "data" / "stages.json")
STAGE_NAMES = {1: "Input", 2: "Format", 3: "Structure", 4: "Constructs"}
# Written into this file by tools/build_plugin.py. In the source tree it
# stays "unbuilt", which never matches.
EXPECTED_SHA256 = "unbuilt"
EXIT_USAGE = 2
EXIT_INTERNAL = 3
_DIGEST_LENGTH = 64
_LAST_STAGE = 4
_TIMEOUT_SECONDS = 600


def checker_is_intact() -> bool:
    """Say whether the checker file is the one this wrapper holds.

    Returns:
        True if it matches the checksum beside it and the one written
        here.
    """
    try:
        with open(CHECKER, "rb") as handle:
            actual = hashlib.sha256(handle.read()).hexdigest()
        with open(CHECKER + ".sha256", encoding="utf-8") as handle:
            beside = handle.read().split()[0]
    except (OSError, IndexError):
        return False
    return actual == beside == EXPECTED_SHA256


def run_checker(
    root: str, files: list[str], form: str
) -> subprocess.CompletedProcess[str]:
    """Run the checker on files.

    Args:
        root: The directory that paths are relative to.
        files: The files to check.
        form: The format of the verdict, `text` or `json`.

    Returns:
        The finished process, with its output. A run that does not
        finish in time is given as one that exited 3, with a
        message on stderr and no output.
    """
    command = [
        sys.executable,
        "-B",
        CHECKER,
        "check",
        "--root",
        root,
        "--format",
        form,
    ] + files
    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return _unfinished(command)


def _unfinished(command: list[str]) -> subprocess.CompletedProcess[str]:
    """Give the result of a run that did not finish in time.

    Args:
        command: The command that was run.

    Returns:
        A run that exited 3, with a message on stderr and no output.
    """
    return subprocess.CompletedProcess(
        command,
        EXIT_INTERNAL,
        "",
        "check.py: the checker did not finish within "
        f"{_TIMEOUT_SECONDS} seconds, so there is no verdict\n",
    )


def verify(arguments: list[str]) -> int:
    """Compare the checker file with a published checksum.

    The caller got the checksum from outside this folder (the Release
    notes).

    Args:
        arguments: The arguments after `--verify`.

    Returns:
        The exit code.
    """
    published = arguments[0].strip().lower() if len(arguments) == 1 else ""
    if len(published) != _DIGEST_LENGTH or any(
        char not in "0123456789abcdef" for char in published
    ):
        sys.stderr.write(
            "usage: check.py --verify SHA256   (64 hexadecimal "
            "digits, from the GitHub Release notes)\n"
        )
        return EXIT_USAGE
    try:
        with open(CHECKER, "rb") as handle:
            actual = hashlib.sha256(handle.read()).hexdigest()
    except OSError:
        sys.stderr.write("check.py: bashcheck.pyz is missing\n")
        return EXIT_INTERNAL
    if actual != published:
        sys.stderr.write(
            f"check.py: bashcheck.pyz is {actual}, not the published "
            f"{published}\n"
        )
        return EXIT_INTERNAL
    sys.stdout.write(f"bashcheck.pyz matches the published SHA-256 {actual}\n")
    return 0


def plan(verdict: dict[str, object]) -> str:
    """Group the findings of a verdict by stage and rule.

    Args:
        verdict: The checker's JSON verdict.

    Returns:
        The text of the plan.
    """
    with open(STAGES, encoding="utf-8") as handle:
        stages = json.load(handle)
    groups = {}
    for file in verdict["files"]:
        for finding in file["findings"]:
            key = (stages.get(finding["rule"], _LAST_STAGE), finding["rule"])
            groups.setdefault(key, []).append((file["path"], finding))
    lines = [f"{verdict['summary']} Fix one group, then run the check again."]
    for (stage, rule), items in sorted(groups.items()):
        first = items[0][1]
        lines.append(
            f"\nStage {stage} ({STAGE_NAMES[stage]}) {rule}: "
            f"{len(items)} finding(s)"
        )
        lines.append(f"  Fix: {first['fix']}")
        for path, finding in items:
            where = finding["location"]
            lines.append(
                f"  {path}:{where['line']}:{where['column']}  "
                f"{finding['detail']}"
            )
    return "\n".join(lines) + "\n"


def hook() -> int:
    """Check the script that a tool call has written.

    Returns:
        0 if there is nothing to report, 2 with the findings on stderr.
    """
    path = _hooked_script()
    if path is None:
        return 0
    result = run_checker(str(Path(path).parent), [path], "text")
    if result.returncode == 0:
        return 0
    sys.stderr.write(result.stdout or result.stderr)
    return EXIT_USAGE


def _hooked_script() -> str | None:
    """Find the script that the hook should check.

    Returns:
        Its path, or None if the hook is off or there is no script.
    """
    path = ""
    if os.environ.get("BASHCHECK_HOOK") == "1":
        try:
            path = json.load(sys.stdin)["tool_input"]["file_path"]
        except (ValueError, KeyError, TypeError):
            path = ""
    if not isinstance(path, str):
        return None
    if not path.endswith(".sh") or not _is_file(path):
        return None
    return path


def _is_file(name: str) -> bool:
    """Say whether a name is that of a regular file, links followed.

    The name is used as given: a trailing `/` is not dropped. A name
    that cannot be looked up for any reason is not a file.

    Args:
        name: The name.

    Returns:
        True if it is a regular file.
    """
    try:
        mode = os.stat(name).st_mode
    except (OSError, ValueError):
        return False
    return stat.S_ISREG(mode)


def check(arguments: list[str]) -> int:
    """Check the files named on the command line.

    Args:
        arguments: The arguments of the run.

    Returns:
        The exit code.
    """
    root, show_plan, files = _read_arguments(arguments)
    if not files or not root:
        sys.stderr.write("usage: check.py [--root DIR] [--plan] FILE...\n")
        return EXIT_USAGE
    result = run_checker(root, files, "json")
    if show_plan and result.returncode in (0, 1):
        sys.stdout.write(plan(json.loads(result.stdout)))
    else:
        sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode


def _read_arguments(arguments: list[str]) -> tuple[str, bool, list[str]]:
    """Read the options and files of a check.

    Args:
        arguments: The arguments of the run.

    Returns:
        (root, whether to plan, files).
    """
    root, show_plan, files = os.getcwd(), False, []
    remaining = iter(arguments)
    for argument in remaining:
        if argument == "--root":
            root = next(remaining, "")
        elif argument == "--plan":
            show_plan = True
        else:
            files.append(argument)
    return root, show_plan, files


def main(argv: list[str] | None = None) -> int:
    """Run the wrapper.

    Args:
        argv: The arguments of the run, or None for those of the
            process.

    Returns:
        The exit code.
    """
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--verify"]:
        code = verify(argv[1:])
    elif not checker_is_intact():
        sys.stderr.write(
            "check.py: bashcheck.pyz is missing or does not match "
            "bashcheck.pyz.sha256\n"
        )
        code = EXIT_INTERNAL
    elif argv == ["--hook"]:
        code = hook()
    else:
        code = check(argv)
    return code


if __name__ == "__main__":
    sys.exit(main())
