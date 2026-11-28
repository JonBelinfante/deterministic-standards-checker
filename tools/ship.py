"""Commit, push, open (or reuse) a pull request, wait for its checks, and optionally squash-merge it.

    python3 tools/ship.py -m "Title" [--body TEXT] [--all] [--merge]

Run on a feature branch (never main). Without --all it commits only what is already staged; with --all it stages every change
first. The commit and the pull request end with the attribution lines the project uses. --merge squash-merges and deletes the
branch once every check has passed, then returns to main and pulls. Needs git and gh (logged in). Exit 0 done, 1 a step failed.
"""
import argparse
import json
import subprocess
import sys
import time

COMMIT_TRAILER = "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
PR_TRAILER = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"


class Problem(Exception):
    """A step failed."""


def run(command: list, capture: bool = True, check: bool = True) -> str:
    done = subprocess.run(command, capture_output=capture, text=True, check=False)
    if check and done.returncode != 0:
        raise Problem(f"{' '.join(command[:3])} failed:\n{done.stdout}{done.stderr}")
    return done.stdout.strip() if capture else ""


def wait_for_checks(branch: str, attempts: int = 6, pause: int = 10):
    """`gh pr checks --watch`, retried while GitHub has not yet registered any check for the new push."""
    for attempt in range(attempts):
        watched = subprocess.run(["gh", "pr", "checks", branch, "--watch"], capture_output=True, text=True, check=False)
        if watched.stdout.strip():
            return watched
        if attempt < attempts - 1:
            time.sleep(pause)
    raise Problem("no checks were reported for the pull request: not merging")


def check_state(branch: str) -> tuple:
    """(passed, text) from `gh pr checks --json`: every check must have passed or been skipped, and at least one must have
    passed. A skipped check (the `full` job on a pull request) does not block; a failed, cancelled or pending one does."""
    rows = json.loads(run(["gh", "pr", "checks", branch, "--json", "name,bucket"], check=False) or "[]")
    counts = {}
    for row in rows:
        counts[row["bucket"]] = counts.get(row["bucket"], 0) + 1
    text = ", ".join(f"{n} {bucket}" for bucket, n in sorted(counts.items())) or "no checks"
    return bool(counts.get("pass")) and set(counts) <= {"pass", "skipping"}, text


def ship(title: str, body: str, stage_all: bool, merge: bool) -> None:
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"])
    if branch in ("main", "master"):
        raise Problem(f"on {branch}: make a branch first")
    if stage_all:
        run(["git", "add", "-A"])
    if run(["git", "diff", "--cached", "--name-only"]):
        run(["git", "commit", "-q", "-m", f"{title}\n\n{COMMIT_TRAILER}"])
        print(f"committed on {branch}")
    elif run(["git", "status", "--porcelain"]):
        raise Problem("nothing is staged but there are changes: stage them or use --all")
    run(["git", "push", "-q", "-u", "origin", branch])
    # only an open pull request is reused: an earlier one for the same branch name may be closed, with its old checks
    existing = run(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "url", "-q", ".[].url"], check=False)
    if existing:
        pr = existing.splitlines()[0]
    else:
        pr = run(["gh", "pr", "create", "--base", "main", "--head", branch, "--title", title,
                  "--body", f"{body}\n\n{PR_TRAILER}"]).splitlines()[-1]
    print(f"pull request: {pr}")
    print("waiting for the checks")
    wait_for_checks(pr)
    passed, text = check_state(pr)
    print(f"checks: {text}")
    if not passed:
        raise Problem("a check failed or did not finish: not merging")
    if merge:
        run(["gh", "pr", "merge", pr, "--squash", "--delete-branch", "--subject", title, "--body", COMMIT_TRAILER])
        run(["git", "checkout", "-q", "main"])
        run(["git", "pull", "-q"])
        print("merged; main is up to date: " + run(["git", "log", "--oneline", "-1"]))


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="ship", description=__doc__.split("\n")[0])
    parser.add_argument("-m", "--message", required=True)
    parser.add_argument("--body", default="")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args(argv)
    try:
        ship(args.message, args.body, args.all, args.merge)
    except Problem as problem:
        print(f"ship: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
