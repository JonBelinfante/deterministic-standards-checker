#!/usr/bin/env python3
"""Run the bundled Docker Compose checker on files, after checking the file's SHA-256 (decision 012, as decision 019).

    check.py --env-file FILE [--root DIR] [--plan] FILE...   JSON verdict (or, with --plan, findings grouped by stage and rule)
    check.py --hook                                          read a tool-call record on stdin; check a written .yaml or .yml
                                                             file when COMPOSECHECK_HOOK=1, with the .env or .env.example
                                                             beside it
    check.py --verify SHA256                                 compare composecheck.pyz with the checksum published in the
                                                             GitHub Release notes

The checker's output is passed through unchanged, so the bytes equal the command line's. --plan and --hook only regroup
or select; they add no rule. Exit codes are the checker's (0 conforms, 1 does not, 2 usage or input error, 3 the checker
did not run); a missing or altered checker file is 3.
The digest is written into this file at build time and must also match the checksum file beside the checker, so
replacing the checker takes two changes. This catches damage and a careless swap; it is not protection against someone
who can rewrite this whole folder.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "composecheck.pyz")
STAGES = os.path.join(os.path.dirname(HERE), "data", "stages.json")
STAGE_NAMES = {1: "Input", 2: "Format", 3: "Structure", 4: "Constructs"}
# Written into this file by tools/build_plugin.py. In the source tree it stays "unbuilt", which never matches.
EXPECTED_SHA256 = "unbuilt"


def checker_is_intact() -> bool:
    try:
        with open(CHECKER, "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
        with open(CHECKER + ".sha256", encoding="utf-8") as f:
            beside = f.read().split()[0]
    except (OSError, IndexError):
        return False
    return actual == beside == EXPECTED_SHA256


def run_checker(root: str, env_file: str, files: list, form: str):
    command = [sys.executable, "-B", CHECKER, "check", "--root", root, "--env-file", env_file, "--format", form] + files
    return subprocess.run(command, capture_output=True, text=True, check=False)


def verify(arguments: list) -> int:
    """Compare the checker file with a checksum the caller got from outside this folder (the Release notes)."""
    published = arguments[0].strip().lower() if len(arguments) == 1 else ""
    if len(published) != 64 or any(c not in "0123456789abcdef" for c in published):
        sys.stderr.write("usage: check.py --verify SHA256   (64 hexadecimal digits, from the GitHub Release notes)\n")
        return 2
    try:
        with open(CHECKER, "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
    except OSError:
        sys.stderr.write("check.py: composecheck.pyz is missing\n")
        return 3
    if actual != published:
        sys.stderr.write(f"check.py: composecheck.pyz is {actual}, not the published {published}\n")
        return 3
    sys.stdout.write(f"composecheck.pyz matches the published SHA-256 {actual}\n")
    return 0


def plan(verdict: dict) -> str:
    with open(STAGES, encoding="utf-8") as f:
        stages = json.load(f)
    groups = {}
    for file in verdict["files"]:
        for finding in file["findings"]:
            key = (stages.get(finding["rule"], 4), finding["rule"])
            groups.setdefault(key, []).append((file["path"], finding))
    lines = [f"Result: {verdict['result']}. Fix one group, then run the check again."]
    for (stage, rule), items in sorted(groups.items()):
        first = items[0][1]
        lines.append(f"\nStage {stage} ({STAGE_NAMES[stage]}) {rule}: {len(items)} finding(s)")
        lines.append(f"  Fix: {first['fix']}")
        for path, finding in items:
            where = finding["location"]
            lines.append(f"  {path}:{where['line']}:{where['column']}  {finding['detail']}")
    return "\n".join(lines) + "\n"


def hook() -> int:
    if os.environ.get("COMPOSECHECK_HOOK") != "1":
        return 0
    try:
        path = json.load(sys.stdin)["tool_input"]["file_path"]
    except (ValueError, KeyError, TypeError):
        return 0
    if not path.endswith((".yaml", ".yml")) or not os.path.isfile(path):
        return 0
    folder = os.path.dirname(path)
    env_file = next((name for name in (".env", ".env.example") if os.path.isfile(os.path.join(folder, name))), None)
    if env_file is None:
        return 0  # without an env file the port rule cannot be judged; the hook says nothing rather than guess
    result = run_checker(folder, env_file, [os.path.basename(path)], "text")
    if result.returncode == 0:
        return 0
    sys.stderr.write(result.stdout or result.stderr)
    return 2


def main(argv: list) -> int:
    if argv[:1] == ["--verify"]:
        return verify(argv[1:])
    if not checker_is_intact():
        sys.stderr.write("check.py: composecheck.pyz is missing or does not match composecheck.pyz.sha256\n")
        return 3
    if argv == ["--hook"]:
        return hook()
    root, env_file, show_plan, files = os.getcwd(), None, False, []
    args = iter(argv)
    for arg in args:
        if arg == "--root":
            root = next(args, "")
        elif arg == "--env-file":
            env_file = next(args, "")
        elif arg == "--plan":
            show_plan = True
        else:
            files.append(arg)
    if not files or not root or not env_file:
        sys.stderr.write("usage: check.py --env-file FILE [--root DIR] [--plan] FILE...\n")
        return 2
    result = run_checker(root, env_file, files, "json")
    if show_plan and result.returncode in (0, 1):
        sys.stdout.write(plan(json.loads(result.stdout)))
    else:
        sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
