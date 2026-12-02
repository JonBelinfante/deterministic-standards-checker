"""Release one flavour from a clean main: bump, merge, wait for CI where it is the proof, release, watch the workflow, install.

    python3 tools/ship_release.py --flavour bash|docker-compose|docker|python --version X.Y.Z [--first] [--dry-run] [--no-install]

Run from anywhere in the repository, on a clean `main` level with origin/main. The steps, each stopping the whole run when it
fails (nothing is tagged before the last two):

  1. a branch `release/<tag>` and `make bump` (with --first: the first release, which keeps the version)
  2. tools/ship.py: commit, push, pull request, wait for its checks, squash-merge, back on main
  3. `make release TAG=<tag>`: every check, the whole gate, build, tag, push and the GitHub Release (it refuses before the tag if
     anything fails; for Bash the gate includes the 12 to 20 minute coverage run, Bash decision 027)
  4. wait for the release workflow, which rebuilds on a clean runner and compares the checksum
  5. `make plugin-install` (skipped with --no-install). Then run /reload-plugins in Claude Code.

--dry-run shows what the bump would change and stops: nothing is written, pushed or merged. A release is made only when Jon
asks (docs/releasing.md); this tool is how, not whether. Needs git, gh (logged in), make and python3.
"""
import argparse
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)  # so that `python3 ../tools/ship_release.py` finds this folder's `tools` and not a flavour's

from tools import ship  # noqa: E402

# flavour: (folder, tag prefix, release workflow, title name)
FLAVOURS = {
    "bash": ("bash", "v", "release.yml", "Bash"),
    "docker-compose": ("docker-compose", "compose-v", "docker-compose-release.yml", "Compose"),
    "docker": ("docker", "dockerfile-v", "dockerfile-release.yml", "Dockerfile"),
    "python": ("python", "python-v", "python-release.yml", "Python"),
}


class Problem(Exception):
    """A step failed; nothing after it was done."""


def run(command: list, cwd: str = ROOT, capture: bool = True) -> str:
    done = subprocess.run(command, cwd=cwd, capture_output=capture, text=True, check=False)
    if done.returncode != 0:
        raise Problem(f"{' '.join(command[:3])} failed" + (f":\n{done.stdout}{done.stderr}" if capture else ""))
    return done.stdout.strip() if capture else ""


def check_start() -> None:
    if run(["git", "rev-parse", "--abbrev-ref", "HEAD"]) != "main":
        raise Problem("not on main")
    if run(["git", "status", "--porcelain"]):
        raise Problem("there are uncommitted changes")
    run(["git", "fetch", "--quiet", "origin"])
    if run(["git", "rev-parse", "HEAD"]) != run(["git", "rev-parse", "origin/main"]):
        raise Problem("main is not level with origin/main: push or pull first")


def wait_for_run(workflow: str, sha: str, event: str = "push", attempts: int = 30, pause: int = 10) -> None:
    """Wait until the workflow's run on this commit appears, then until it ends; it must have succeeded."""
    for attempt in range(attempts):
        runs = json.loads(run(["gh", "run", "list", "--workflow", workflow, "--commit", sha, "--event", event,
                               "--json", "databaseId", "--limit", "1"]) or "[]")
        if runs:
            break
        if attempt < attempts - 1:
            time.sleep(pause)
    else:
        raise Problem(f"no {workflow} run appeared for commit {sha[:10]}")
    done = subprocess.run(["gh", "run", "watch", str(runs[0]["databaseId"]), "--exit-status"], cwd=ROOT,
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise Problem(f"{workflow} did not succeed for commit {sha[:10]}:\n{done.stdout[-1500:]}")


def ship_release(flavour: str, version: str, first: bool, dry_run: bool, install: bool) -> None:
    folder, prefix, workflow, name = FLAVOURS[flavour]
    tag = f"{prefix}{version}"
    where = os.path.join(ROOT, folder)
    check_start()
    if dry_run:
        print(f"dry run: the bump {tag} would change:")
        bump = ["python3", "-B", "-m", "tools.bump_version", "--version", version, "--dry-run"] + (["--first"] if first else [])
        print(run(bump, cwd=where))
        print("dry run: nothing written, pushed or merged")
        return
    print(f"1. branch release/{tag} and the bump")
    run(["git", "checkout", "-q", "-b", f"release/{tag}"])
    run(["make", "bump", f"VERSION={version}"] + (["FIRST=--first"] if first else []), cwd=where)
    print("2. pull request, checks, merge")
    ship.ship(f"{name} checker {version}: bump and CHANGELOG", "Release bump made by tools/ship_release.py.", True, True)
    sha = run(["git", "rev-parse", "HEAD"])
    print(f"3. make release TAG={tag}")
    run(["make", "release", f"TAG={tag}"], cwd=where, capture=False)
    print(f"4. waiting for {workflow}")
    wait_for_run(workflow, sha)
    if install:
        print("5. make plugin-install")
        run(["make", "plugin-install"], cwd=where, capture=False)
        print("done: run /reload-plugins in Claude Code")
    else:
        print("done")


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="ship_release", description=__doc__.split("\n")[0])
    parser.add_argument("--flavour", required=True, choices=sorted(FLAVOURS))
    parser.add_argument("--version", required=True)
    parser.add_argument("--first", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-install", action="store_true")
    args = parser.parse_args(argv)
    try:
        ship_release(args.flavour, args.version, args.first, args.dry_run, not args.no_install)
    except (Problem, ship.Problem) as problem:
        print(f"ship_release: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
