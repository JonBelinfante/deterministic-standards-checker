#!/usr/bin/env python3
# python-kind: script
"""List, and remove, the agent worktrees under `.claude/worktrees/`.

Usage:
    python3 -B -m tools.prune_worktrees [--apply] [--force]

Without options each worktree is listed with what would be lost if it
were removed: uncommitted files, and commits that no other local branch
holds. With `--apply` every worktree that loses nothing is removed
together with its branch. With `--apply --force` the others are removed
too. Nothing outside `.claude/worktrees/` is touched, and no remote is
contacted.

Exit codes:
    0  the list was written, or every chosen worktree was removed.
    1  a worktree could not be removed.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys

from tools.agent_tools import events

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ".claude/worktrees/"
SECONDS = 120
SUBCOMMAND = "worktree"
WORKTREE = f"{SUBCOMMAND} "
HEADS = "refs/heads/"
BRANCH = f"branch {HEADS}"
EXIT_OK = 0
EXIT_FAILED = 1


@dataclass(frozen=True)
class Tree:
    """One worktree.

    Attributes:
        path: Its folder.
        branch: Its branch, or an empty string when it has none.
        dirty: The number of uncommitted files.
        unique: The number of commits that no other branch holds.
    """

    path: Path
    branch: str
    dirty: int
    unique: int

    @property
    def safe(self) -> bool:
        """Say whether removing it loses nothing.

        Returns:
            True when it has no uncommitted file and no unique commit.
        """
        return self.dirty == 0 and self.unique == 0


def git(*arguments: str,
        cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Run git.

    Args:
        *arguments: The arguments.
        cwd: The folder to run in. The repository by default.

    Returns:
        The finished process.
    """
    return subprocess.run(
        ["git", "-C", str(cwd or ROOT), *arguments], capture_output=True,
        text=True, check=False, timeout=SECONDS)


def listed() -> list[tuple[Path, str]]:
    """Find the agent worktrees.

    Returns:
        The folder and the branch of each, in the order git lists them.
    """
    found: list[tuple[Path, str]] = []
    path, branch = None, ""
    for line in git(SUBCOMMAND, "list", "--porcelain").stdout.splitlines() + [
            ""]:
        if line.startswith(WORKTREE):
            path, branch = Path(line[len(WORKTREE):]), ""
        elif line.startswith(BRANCH):
            branch = line[len(BRANCH):]
        elif not line and path is not None:
            if FOLDER in path.as_posix() + "/":
                found.append((path, branch))
            path = None
    return found


def inspect(path: Path, branch: str) -> Tree:
    """Measure what removing a worktree would lose.

    Args:
        path: The worktree.
        branch: Its branch.

    Returns:
        The worktree with its counts. A count that cannot be read is
        taken as 1, so the worktree is not called safe.
    """
    status = git("status", "--porcelain", cwd=path)
    dirty = len(status.stdout.splitlines()) if status.returncode == 0 else 1
    others = git("for-each-ref", "--format=%(refname)", HEADS, "refs/remotes/")
    refs = [name for name in others.stdout.split()
            if name != f"{HEADS}{branch}"]
    count = git("rev-list", "--count", "HEAD", "--not", *refs, cwd=path)
    unique = int(count.stdout) if count.returncode == 0 else 1
    return Tree(path, branch, dirty, unique)


def remove(tree: Tree) -> bool:
    """Remove a worktree and its branch.

    Args:
        tree: The worktree.

    Returns:
        True when the worktree is gone.
    """
    events.log(ROOT, "prune_worktrees", events.STEP,
               step="remove", worktree=tree.path.name, branch=tree.branch)
    done = git(SUBCOMMAND, "remove", "--force", str(tree.path))
    if done.returncode == 0 and tree.branch:
        git("branch", "-D", tree.branch)
    return done.returncode == 0


def report(trees: Sequence[Tree]) -> None:
    """Write what each worktree would lose.

    Args:
        trees: The worktrees.
    """
    for tree in trees:
        note = "safe" if tree.safe else (
            f"{tree.dirty} uncommitted, {tree.unique} unique commits")
        sys.stdout.write(f"{tree.path.name}  {note}\n")


def selected(trees: Sequence[Tree], apply: bool, force: bool) -> list[Tree]:
    """Choose the worktrees to remove.

    Args:
        trees: The worktrees.
        apply: Whether anything is removed at all.
        force: Whether a worktree that would lose something is removed.

    Returns:
        The safe worktrees, or all of them with `force`; none without
        `apply`.
    """
    if not apply:
        return []
    return [tree for tree in trees if tree.safe or force]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the tool.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="prune_worktrees")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--force", action="store_true")
    arguments = parser.parse_args(argv)
    trees = [inspect(*pair) for pair in listed()]
    report(trees)
    chosen = selected(trees, arguments.apply, arguments.force)
    failed = [tree for tree in chosen if not remove(tree)]
    sys.stdout.write(f"{len(trees)} listed, {len(chosen) - len(failed)} "
                     f"removed, {len(failed)} failed\n")
    git(SUBCOMMAND, "prune")
    return EXIT_FAILED if failed else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
