#!/usr/bin/env python3
# python-kind: script
"""Prove that golden samples and clauses did not change after hand-over.

Usage:
    golden_freeze save FLAVOUR RULE-ID... --out MANIFEST
    golden_freeze check MANIFEST [--root DIR]

Run it as `python3 -B -m tools.agent_tools.golden_freeze`.

`save` records the SHA-256 of every file in the rules' golden folders,
of each clause file that names one of the rules, and of the tracked
files that decide how the work is tested: the flavour's Makefile, its
golden, clause and architecture tests, its tools/, the agent tools and
the agents' hooks, definitions and settings. `check` compares
the repository with the manifest, or with `--root` compares another
checkout of it, such as an agent's worktree. `save` writes MANIFEST
inside the repository. `check` reads it from anywhere.

Exit codes:
    0  the manifest was saved, or nothing has changed.
    1  a file was added, removed or changed.
    2  an unknown flavour or rule, or a manifest that cannot be used.
    3  git could not list the tracked files.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import hashlib
import json
from pathlib import Path
import sys

from tools.agent_tools import common, golden

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
SECONDS = 60
FLAVOUR_HARNESS = (
    "Makefile", "tests/test_golden.py", "tests/test_clauses.py",
    "tests/test_architecture.py", "tools",
)
SHARED_HARNESS = (
    ".claude/hooks", ".claude/agents", ".claude/settings.json",
    "tools/agent_tools",
)
FLAVOUR = "flavour"
RULES = "rules"
FILES = "files"
CACHE = "__pycache__"


def _golden_files(folder: Path) -> list[Path]:
    return [path for path in folder.rglob("*") if path.is_file()]


def _clause_files(
    root: Path, flavour: common.Flavour, rule: str
) -> list[Path]:
    short = rule[len(flavour.rule_prefix):]
    folder = root / flavour.folder / "tools" / "clauses"
    quoted = f'"{short}"'
    return [
        path for path in folder.glob("*.py")
        if quoted in path.read_text(encoding=ENCODING)
    ]


def _harness_files(root: Path, flavour: common.Flavour) -> list[Path]:
    # Tracked files only, so caches, environments and other agents'
    # worktrees are not counted.
    paths = [f"{flavour.folder}/{name}" for name in FLAVOUR_HARNESS]
    command = ["git", "ls-files", "-z", "--", *paths, *SHARED_HARNESS]
    done = common.run(command, root, SECONDS)
    if done.code != 0:
        message = f"git could not list the tracked files: {done.output}"
        raise common.CannotRunError(message)
    names = done.output.split("\0")
    return [root / name for name in names if (root / name).is_file()]


def _digests(
    root: Path, flavour: common.Flavour, rules: list[str]
) -> dict[str, str]:
    paths = set(_harness_files(root, flavour))
    for rule in rules:
        paths.update(_golden_files(golden.folder_of(root, flavour, rule)))
        paths.update(_clause_files(root, flavour, rule))
    return {
        path.relative_to(root).as_posix():
            hashlib.sha256(path.read_bytes()).hexdigest()
        for path in paths if CACHE not in path.parts
    }


def _manifest_path(name: str) -> Path:
    path = common.inside(ROOT, name)
    if "golden" in path.relative_to(ROOT).parts:
        message = "the manifest cannot be inside a golden folder"
        raise common.UsageError(message)
    return path


def _save(arguments: argparse.Namespace) -> int:
    flavour = common.load_flavours()[arguments.flavour]
    rules = sorted(set(arguments.rules))
    target = _manifest_path(arguments.out)
    for rule in rules:
        if not golden.folder_of(ROOT, flavour, rule).is_dir():
            message = f"no golden folder: {rule}"
            raise common.UsageError(message)
    files = _digests(ROOT, flavour, rules)
    target.parent.mkdir(parents=True, exist_ok=True)
    manifest = {FLAVOUR: flavour.name, RULES: rules, FILES: files}
    target.write_text(common.render(manifest), encoding=ENCODING)
    sys.stdout.write(common.render({"saved": len(files), RULES: rules}))
    return EXIT_OK


def _read(name: str) -> tuple[common.Flavour, list[str], dict[str, str]]:
    path = ROOT / name
    try:
        data = json.loads(path.read_text(encoding=ENCODING))
        flavour = common.load_flavours()[data[FLAVOUR]]
        return flavour, data[RULES], data[FILES]
    except (OSError, ValueError, KeyError, TypeError) as error:
        message = f"not a usable manifest: {name}"
        raise common.UsageError(message) from error


def _check(arguments: argparse.Namespace) -> int:
    flavour, rules, before = _read(arguments.manifest)
    root = arguments.root.resolve()
    if not (root / flavour.folder).is_dir():
        message = f"no {flavour.folder}/ folder under --root"
        raise common.UsageError(message)
    now = _digests(root, flavour, rules)
    report = {
        "added": sorted(set(now) - set(before)),
        "removed": sorted(set(before) - set(now)),
        "changed": sorted(
            name for name in set(now) & set(before)
            if now[name] != before[name]
        ),
    }
    passed = not any(report.values())
    sys.stdout.write(common.render({"passed": passed, **report}))
    return EXIT_OK if passed else EXIT_FAILED


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="golden_freeze", description="Freeze golden samples."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("save")
    save.add_argument(FLAVOUR, choices=sorted(common.load_flavours()))
    save.add_argument(RULES, nargs="+", metavar="RULE-ID")
    save.add_argument("--out", required=True, metavar="MANIFEST")
    save.set_defaults(action=_save)
    check = commands.add_parser("check")
    check.add_argument("manifest", metavar="MANIFEST")
    check.add_argument("--root", type=Path, default=ROOT, metavar="DIR")
    check.set_defaults(action=_check)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Save or check the manifest that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    try:
        return arguments.action(arguments)
    except common.UsageError as error:
        print(f"golden_freeze: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"golden_freeze: {error}", file=sys.stderr)
        return EXIT_CANNOT


if __name__ == "__main__":
    sys.exit(main())
