#!/usr/bin/env python3
# python-kind: script
"""Install the Java plugin into Claude Code and check that it works.

Usage:
    python3.12 -B -m tools.plugin_install

It builds the marketplace into
`~/.claude/local-marketplaces/javacheck` (or below $MARKETPLACE_ROOT),
adds or refreshes it, and reinstalls `java-standard@javacheck`. It
runs the installed `check.py` on a reference file, which must conform,
and confirms that `claude plugin list` shows the plugin enabled.
It needs `claude` on PATH. Run it from `java/`.

Exit codes:
    0  the plugin is installed and enabled.
    1  a step failed.
"""

__all__ = [
    "CLAUDE_SECONDS",
    "EXIT_OK",
    "EXIT_PROBLEM",
    "InstallError",
    "JSON",
    "LIST",
    "MARKET",
    "MARKETPLACE_NAME",
    "PLUGIN",
    "PLUGIN_ID",
    "ROOT",
    "SAMPLE_FILE",
    "SAMPLE_ROOT",
    "add_marketplace",
    "claude",
    "entry_of_plugin",
    "install",
    "main",
    "marketplace_dir",
    "run_installed_check",
]

import json
import os
from pathlib import Path
import subprocess
import sys

from tools import build_plugin

ROOT = build_plugin.ROOT
MARKETPLACE_NAME = build_plugin.MARKETPLACE
PLUGIN_ID = f"{build_plugin.NAME}@{build_plugin.MARKETPLACE}"
SAMPLE_ROOT = "testdata/comfort"
SAMPLE_FILE = "com/example/comfort/Currency.java"
CLAUDE_SECONDS = 300
EXIT_OK = 0
EXIT_PROBLEM = 1
PLUGIN = "plugin"
JSON = "--json"
MARKET = "marketplace"
LIST = "list"


class InstallError(Exception):
    """A step failed."""


def marketplace_dir() -> Path:
    """Find the folder that holds the marketplace.

    Returns:
        The folder, below `$MARKETPLACE_ROOT` or the home folder.
    """
    root = os.environ.get("MARKETPLACE_ROOT") or Path.home()
    return Path(root) / ".claude" / "local-marketplaces" / MARKETPLACE_NAME


def claude(*arguments: str) -> str:
    """Run the `claude` command.

    Args:
        *arguments: The arguments.

    Returns:
        What it printed.

    Raises:
        InstallError: The command failed.
    """
    done = subprocess.run(
        ["claude", *arguments],
        capture_output=True,
        text=True,
        check=False,
        timeout=CLAUDE_SECONDS,
    )
    if done.returncode != 0:
        message = (
            f"claude {' '.join(arguments)} failed:\n"
            f"{done.stdout}{done.stderr}"
        )
        raise InstallError(message)
    return done.stdout


def entry_of_plugin(listing: str) -> dict[str, object] | None:
    """Find the plugin in the output of `claude plugin list --json`.

    Args:
        listing: The JSON text.

    Returns:
        The entry for the plugin, or None.
    """
    for entry in json.loads(listing):
        if entry.get("id") == PLUGIN_ID:
            return entry
    return None


def run_installed_check(install_path: str) -> str:
    """Run the installed wrapper on a reference file.

    Args:
        install_path: The folder where the plugin is installed.

    Returns:
        What the wrapper printed.

    Raises:
        InstallError: The wrapper did not accept the file.
    """
    wrapper = Path(install_path) / "bin" / "check.py"
    done = subprocess.run(
        [
            sys.executable,
            "-B",
            str(wrapper),
            "--plan",
            "--root",
            SAMPLE_ROOT,
            SAMPLE_FILE,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=CLAUDE_SECONDS,
    )
    if done.returncode != 0 or "Result: conforms" not in done.stdout:
        message = (
            f"the installed check.py did not accept {SAMPLE_FILE}:\n"
            f"{done.stdout}{done.stderr}"
        )
        raise InstallError(message)
    return done.stdout.strip()


def add_marketplace(target: Path) -> None:
    """Add the marketplace, or refresh it when it is known.

    Args:
        target: The folder that holds it.
    """
    known = json.loads(claude(PLUGIN, MARKET, LIST, JSON))
    if any(item.get("name") == MARKETPLACE_NAME for item in known):
        claude(PLUGIN, MARKET, "update", MARKETPLACE_NAME)
    else:
        claude(PLUGIN, MARKET, "add", str(target))


def install() -> None:
    """Build, add, install and check the plugin.

    Raises:
        InstallError: A step failed.
    """
    target = marketplace_dir()
    print("building the plugin and its marketplace")
    build_plugin.build(target)
    print("adding the marketplace")
    add_marketplace(target)
    print("installing the plugin from the marketplace")
    if entry_of_plugin(claude(PLUGIN, LIST, JSON)) is not None:
        claude(PLUGIN, "uninstall", PLUGIN_ID, "--keep-data")
    claude(PLUGIN, "install", PLUGIN_ID)
    entry = entry_of_plugin(claude(PLUGIN, LIST, JSON))
    if entry is None:
        message = f"{PLUGIN_ID} is not in claude plugin list"
        raise InstallError(message)
    print(run_installed_check(str(entry["installPath"])).splitlines()[-1])
    if not entry.get("enabled"):
        message = f"{PLUGIN_ID} is listed but not enabled"
        raise InstallError(message)
    print(f"claude plugin list: {PLUGIN_ID} is installed and enabled")
    print(
        "Done. Run /reload-plugins in any Claude Code session that is "
        "already open."
    )


def main() -> int:
    """Install the plugin.

    Returns:
        The exit code.
    """
    try:
        install()
    except InstallError as error:
        print(f"plugin_install: {error}", file=sys.stderr)
        return EXIT_PROBLEM
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
