#!/usr/bin/env python3
# python-kind: script
"""Compare the plugin with the plain checker, byte for byte (AC16).

Usage:
    python3 -B -m tools.plugin_compare [--plugin DIR] [--checker FILE]

The plugin adds no rules, so its verdict must equal the checker's.
Each folder of sample scripts under `testdata/` is checked twice: with
the plugin's `bin/check.py`, and with the checker file as
`check --format json`. The output and the exit code must be the same.
The checker bundled in the plugin must also be the same bytes as the
checker file.

`--plugin DIR` is a built plugin (for example the installed one, whose
folder holds `bin/check.py`). Without it the plugin is built into a
temporary folder. `--checker FILE` is the file to compare with (for
example `bashcheck.pyz` downloaded from the GitHub Release). Without it
the checker is built into a temporary folder.

Exit codes:
    0  the bytes and the exit codes are the same on every run.
    1  a difference, or a plugin or checker that cannot be run.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import NamedTuple

from tools import build_plugin, build_zipapp

EXIT_OK = 0
EXIT_DIFFERENT = 1
ROOT = build_zipapp.ROOT
SAMPLES = ROOT / "testdata"
ARCHIVE = build_zipapp.ARCHIVE
PLUGIN_NAME = build_plugin.NAME
RUN_SECONDS = 700
PREFIX = "plugin-compare: "


class Run(NamedTuple):
    """What a run gave."""

    code: int
    out: str
    err: str


def sample_folders(samples: Path) -> list[Path]:
    """List the folders that hold sample scripts.

    Args:
        samples: The folder to look below.

    Returns:
        The folders with at least one `.sh` file, in sorted order.
    """
    return sorted({path.parent for path in samples.rglob("*.sh")})


def run(command: list[str]) -> Run:
    """Run a command and keep what it gives.

    Args:
        command: The command.

    Returns:
        The exit code, standard output and standard error.
    """
    done = subprocess.run(
        command, capture_output=True, text=True, check=False,
        timeout=RUN_SECONDS)
    return Run(done.returncode, done.stdout, done.stderr)


def both_routes(
    wrapper: Path, checker: Path, folder: Path
) -> tuple[Run, Run]:
    """Check one folder by the plugin and by the checker file.

    Args:
        wrapper: The plugin's `bin/check.py`.
        checker: The checker file.
        folder: The folder of sample scripts, used as the root.

    Returns:
        The result by the plugin and the result by the checker file.
    """
    names = sorted(str(path) for path in folder.glob("*.sh"))
    plugin_run = run(
        [sys.executable, "-B", str(wrapper), "--root", str(folder), *names])
    plain_run = run(
        [sys.executable, "-B", str(checker), "check", "--root",
         str(folder), "--format", "json", *names])
    return plugin_run, plain_run


def differences(plugin_run: Run, plain_run: Run) -> list[str]:
    """Say how two runs differ.

    Args:
        plugin_run: The result by the plugin.
        plain_run: The result by the checker file.

    Returns:
        One line for each difference; empty when they are the same.
    """
    checks = (
        ("exit code", plugin_run.code, plain_run.code),
        ("standard output", plugin_run.out, plain_run.out),
        ("standard error", plugin_run.err, plain_run.err),
    )
    return [f"{label} differs" for label, left, right in checks
            if left != right]


def compare(plugin: Path, checker: Path, samples: Path) -> list[str]:
    """Compare the two routes on every folder of samples.

    Args:
        plugin: The built plugin folder.
        checker: The checker file.
        samples: The folder of samples.

    Returns:
        The problems; empty when the routes agree everywhere.
    """
    bundled = plugin / "bin" / ARCHIVE
    problems = []
    if bundled.read_bytes() != checker.read_bytes():
        problems.append(f"{bundled} is not the same bytes as {checker}")
    for folder in sample_folders(samples):
        plugin_run, plain_run = both_routes(
            plugin / "bin" / "check.py", checker, folder)
        problems += [f"{folder}: {reason}"
                     for reason in differences(plugin_run, plain_run)]
    return problems


def read_arguments(arguments: list[str]) -> argparse.Namespace:
    """Read the command line.

    Args:
        arguments: The arguments after the program name.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(prog="tools.plugin_compare")
    parser.add_argument("--plugin", type=Path)
    parser.add_argument("--checker", type=Path)
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    """Build what was not given, compare, and report.

    Args:
        arguments: The command line, or None for the process's own.

    Returns:
        The exit code.
    """
    options = read_arguments(
        sys.argv[1:] if arguments is None else arguments)
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        plugin = options.plugin
        if plugin is None:
            build_plugin.build(base / "plugin")
            plugin = base / "plugin" / PLUGIN_NAME
        checker = options.checker
        if checker is None:
            build_zipapp.build(base / "checker")
            checker = base / "checker" / ARCHIVE
        problems = compare(plugin, checker, SAMPLES)
    for problem in problems:
        print(f"{PREFIX}{problem}", file=sys.stderr)
    if problems:
        return EXIT_DIFFERENT
    count = len(sample_folders(SAMPLES))
    print(f"{PREFIX}the plugin and the checker file agree on {count} "
          "folders, byte for byte")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
