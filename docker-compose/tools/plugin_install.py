"""Build the Compose plugin, add its marketplace to Claude Code, install it, and check it is installed (Compose decision 015).

    python3 -B -m tools.plugin_install

Builds the marketplace into ~/.claude/local-marketplaces/composecheck (or $MARKETPLACE_ROOT/.claude/local-marketplaces/composecheck),
adds or refreshes it, reinstalls compose-standard@composecheck, runs the installed check.py on a reference file (it must say
the file conforms) and confirms `claude plugin list` shows the plugin enabled. Needs `claude` on PATH. Run from docker-compose/.
"""
import json
import os
import subprocess
import sys

from tools import build_plugin

DOCKER_DIR = build_plugin.ROOT
MARKETPLACE_NAME = build_plugin.MARKETPLACE
PLUGIN_ID = f"{build_plugin.NAME}@{build_plugin.MARKETPLACE}"
SAMPLE_ROOT = "testdata/comfort"
SAMPLE_FILE = "small.yaml"


class Problem(Exception):
    """A step failed."""


def marketplace_dir() -> str:
    root = os.environ.get("MARKETPLACE_ROOT") or os.path.expanduser("~")
    return os.path.join(root, ".claude", "local-marketplaces", MARKETPLACE_NAME)


def claude(*args: str) -> str:
    done = subprocess.run(["claude", *args], capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise Problem(f"claude {' '.join(args)} failed:\n{done.stdout}{done.stderr}")
    return done.stdout


def entry_of_plugin(listing: str):
    """The entry for the plugin in `claude plugin list --json`, or None."""
    for entry in json.loads(listing):
        if entry.get("id") == PLUGIN_ID:
            return entry
    return None


def run_installed_check(install_path: str) -> str:
    done = subprocess.run([sys.executable, "-B", os.path.join(install_path, "bin", "check.py"), "--plan", "--root", SAMPLE_ROOT,
                           "--env-file", ".env.example", SAMPLE_FILE], cwd=DOCKER_DIR, capture_output=True, text=True, check=False)
    if done.returncode != 0 or "Result: conforms" not in done.stdout:
        raise Problem(f"the installed check.py did not accept {SAMPLE_FILE}:\n{done.stdout}{done.stderr}")
    return done.stdout.strip()


def install() -> None:
    target = marketplace_dir()
    print("building the plugin and its marketplace")
    build_plugin.build(target)
    print("adding the marketplace")
    known = json.loads(claude("plugin", "marketplace", "list", "--json"))
    if any(m.get("name") == MARKETPLACE_NAME for m in known):
        claude("plugin", "marketplace", "update", MARKETPLACE_NAME)
    else:
        claude("plugin", "marketplace", "add", target)
    print("installing the plugin from the marketplace")
    if entry_of_plugin(claude("plugin", "list", "--json")) is not None:
        claude("plugin", "uninstall", PLUGIN_ID, "--keep-data")
    claude("plugin", "install", PLUGIN_ID)
    entry = entry_of_plugin(claude("plugin", "list", "--json"))
    if entry is None:
        raise Problem(f"{PLUGIN_ID} is not in claude plugin list")
    print(run_installed_check(entry["installPath"]).splitlines()[-1])
    if not entry.get("enabled"):
        raise Problem(f"{PLUGIN_ID} is listed but not enabled")
    print(f"claude plugin list: {PLUGIN_ID} is installed and enabled")
    print("Done. Run /reload-plugins in any Claude Code session that is already open.")


def main() -> int:
    try:
        install()
    except Problem as problem:
        print(f"plugin_install: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
