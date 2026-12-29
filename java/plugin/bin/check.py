#!/usr/bin/env python3
# python-kind: script
"""Run the bundled Java checker on files, after checking its SHA-256.

Usage:
    check.py [--root DIR] [--plan] FILE...
    check.py --hook
    check.py --verify SHA256

`--root` is the source root: the folder above the first folder of the
package, so that the path of a file ends with its package (STRUCT-009).
Without options the JSON verdict is printed. With `--plan` the findings
are grouped by stage and rule. With `--hook` a tool-call record is read
on standard input, and a written `.java` file is checked when
JAVACHECK_HOOK=1. With `--verify` the checker file is compared with
the checksum in the GitHub Release notes.

The output of the checker is passed on unchanged, so the bytes equal
the command line's. `--plan` and `--hook` only regroup or select, and
add no rule. The exit codes are the checker's: 0 conforms, 1 does not,
2 is a usage or input error, 3 means the checker did not run. A missing
or altered checker file is 3.

The wrapper starts on Python 3.9 or later. The checker needs 3.12 or
later: when the wrapper runs on an older one, it uses `python3.12`,
`python3.13` or `python3.14` from PATH. With none of them, and for a run
that does not finish in time, there is no verdict and the exit code
is 3.

The digest is written into this file when the plugin is built, and must
also match the checksum file beside the checker, so replacing the
checker takes two changes. This catches damage and a careless swap. It
does not protect against someone who can rewrite this whole folder.

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage or input error.
    3  the checker did not run, did not finish, or its file is damaged.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CHECKER = HERE / "javacheck.pyz"
CHECKSUM = HERE / "javacheck.pyz.sha256"
STAGES = HERE.parent / "data" / "stages.json"
STAGE_NAMES = {1: "Input", 2: "Format", 3: "Structure", 4: "Constructs"}
# Written into this file by tools/build_plugin.py. In the source tree it
# stays "unbuilt", which never matches.
EXPECTED_SHA256 = "unbuilt"
ENCODING = "utf-8"
HOOK_SWITCH = "JAVACHECK_HOOK"
DIGEST_LENGTH = 64
HEX = "0123456789abcdef"
RUN_SECONDS = 120
MINIMUM = (3, 12)
CANDIDATES = ("python3.12", "python3.13", "python3.14")
EXIT_OK = 0
EXIT_USAGE = 2
EXIT_BROKEN = 3
FORMAT = "--format"


def digest_of(path: Path) -> str:
    """Hash a file.

    Args:
        path: The file.

    Returns:
        The SHA-256, in hexadecimal.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checker_is_intact() -> bool:
    """Say whether the checker is the one that was built.

    Returns:
        True when the file, the checksum beside it and the digest in
        this file all agree.
    """
    try:
        actual = digest_of(CHECKER)
        beside = CHECKSUM.read_text(encoding=ENCODING).split()[0]
    except (OSError, IndexError):
        return False
    return actual == beside == EXPECTED_SHA256


def interpreter() -> str | None:
    """Find a Python that can run the checker.

    Returns:
        The one that runs this wrapper when it is new enough, otherwise
        the first candidate on PATH, or None.
    """
    if sys.version_info >= MINIMUM:
        return sys.executable
    found = (shutil.which(name) for name in CANDIDATES)
    return next((path for path in found if path), None)


def no_verdict(reason: str) -> subprocess.CompletedProcess[str]:
    """Give the result of a run that produced no verdict.

    Args:
        reason: Why there is none.

    Returns:
        A run that exited 3, with the reason on stderr and no output.
    """
    return subprocess.CompletedProcess(
        [], EXIT_BROKEN, "", f"check.py: {reason}\n")


def run_checker(root: str, files: list[str],
                form: str) -> subprocess.CompletedProcess[str]:
    """Run the checker.

    Args:
        root: The folder that the file names are relative to.
        files: The file names.
        form: `json` or `text`.

    Returns:
        The finished process, or one that exited 3 when there is no
        Python to run it or it did not finish in time.
    """
    python = interpreter()
    if python is None:
        return no_verdict("the checker needs Python 3.12 or later, and none "
                          "was found on PATH")
    command = [python, "-B", str(CHECKER), "check", "--root", root,
               FORMAT, form, *files]
    try:
        return subprocess.run(command, capture_output=True, text=True,
                              check=False, timeout=RUN_SECONDS)
    except subprocess.TimeoutExpired:
        return no_verdict(f"the checker did not finish within {RUN_SECONDS} "
                          "seconds")


def verify(arguments: list[str]) -> int:
    """Compare the checker file with a checksum from outside.

    Args:
        arguments: The one checksum.

    Returns:
        The exit code.
    """
    published = arguments[0].strip().lower() if len(arguments) == 1 else ""
    if len(published) != DIGEST_LENGTH or set(published) - set(HEX):
        sys.stderr.write("usage: check.py --verify SHA256   (64 hexadecimal "
                         "digits, from the GitHub Release notes)\n")
        return EXIT_USAGE
    try:
        actual = digest_of(CHECKER)
    except OSError:
        sys.stderr.write("check.py: javacheck.pyz is missing\n")
        return EXIT_BROKEN
    if actual != published:
        sys.stderr.write(f"check.py: javacheck.pyz is {actual}, not the "
                         f"published {published}\n")
        return EXIT_BROKEN
    sys.stdout.write(f"javacheck.pyz matches the published SHA-256 "
                     f"{actual}\n")
    return EXIT_OK


def group_findings(
    verdict: dict[str, object], stages: dict[str, int]
) -> dict[tuple[int, str], list[tuple[str, dict[str, object]]]]:
    """Group the findings of a verdict by stage and rule.

    Args:
        verdict: The decoded JSON verdict.
        stages: The stage of each rule.

    Returns:
        The path and finding of each, by stage and rule.
    """
    groups: dict[tuple[int, str], list[tuple[str, dict[str, object]]]] = {}
    for file in verdict["files"]:
        for finding in file["findings"]:
            key = (stages.get(finding["rule"], len(STAGE_NAMES)),
                   finding["rule"])
            groups.setdefault(key, []).append((file["path"], finding))
    return groups


def plan(verdict: dict[str, object]) -> str:
    """Write the findings grouped by stage and rule.

    Args:
        verdict: The decoded JSON verdict.

    Returns:
        The text, with the first fix of each group.
    """
    stages = json.loads(STAGES.read_text(encoding=ENCODING))
    lines = [f"Result: {verdict['result']}. Fix one group, then run the "
             "check again."]
    groups = group_findings(verdict, stages)
    for (stage, rule), items in sorted(groups.items()):
        lines.append(f"\nStage {stage} ({STAGE_NAMES[stage]}) {rule}: "
                     f"{len(items)} finding(s)")
        lines.append(f"  Fix: {items[0][1]['fix']}")
        for path, finding in items:
            where = finding["location"]
            lines.append(f"  {path}:{where['line']}:{where['column']}  "
                         f"{finding['detail']}")
    return "\n".join(lines) + "\n"


def hook_target(record: str) -> Path | None:
    """Find the Java file that a tool call wrote.

    Args:
        record: The tool-call record, as JSON.

    Returns:
        The path of a `.java` file that exists, or None.
    """
    try:
        path = Path(json.loads(record)["tool_input"]["file_path"])
    except (ValueError, KeyError, TypeError):
        return None
    return path if path.suffix == ".java" and path.is_file() else None


def hook() -> int:
    """Check a file that was just written, when the hook is switched on.

    The root is the root of the file system, and the file is named by
    its whole path. The standard compares the folders of the path with
    the package (STRUCT-009), and the hook cannot know where the source
    root is. The end of the path is what is compared, so the verdict is
    the one that the source root would give.

    Returns:
        0 when nothing is wrong or nothing is checked, 2 with the
        findings on standard error when the file does not conform.
    """
    if os.environ.get(HOOK_SWITCH) != "1":
        return EXIT_OK
    target = hook_target(sys.stdin.read())
    if target is None:
        return EXIT_OK
    result = run_checker(target.anchor, [str(target)], "text")
    if result.returncode == 0:
        return EXIT_OK
    sys.stderr.write(result.stdout or result.stderr)
    return EXIT_USAGE


def parse(argv: list[str]) -> tuple[str, bool, list[str]]:
    """Read the options of a check.

    Args:
        argv: The arguments.

    Returns:
        The root, whether `--plan` was given, and the files.
    """
    root, show_plan, files = str(Path.cwd()), False, []
    arguments = iter(argv)
    for argument in arguments:
        if argument == "--root":
            root = next(arguments, "")
        elif argument == "--plan":
            show_plan = True
        else:
            files.append(argument)
    return root, show_plan, files


def check_files(argv: list[str]) -> int:
    """Check the files that the arguments name.

    Args:
        argv: The arguments.

    Returns:
        The exit code of the checker, or 2 for a usage error.
    """
    root, show_plan, files = parse(argv)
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


def main() -> int:
    """Run the wrapper on the arguments of the process.

    Returns:
        The exit code.
    """
    argv = sys.argv[1:]
    if argv[:1] == ["--verify"]:
        return verify(argv[1:])
    if not checker_is_intact():
        sys.stderr.write("check.py: javacheck.pyz is missing or does not "
                         "match javacheck.pyz.sha256\n")
        return EXIT_BROKEN
    if argv == ["--hook"]:
        return hook()
    return check_files(argv)


if __name__ == "__main__":
    sys.exit(main())
