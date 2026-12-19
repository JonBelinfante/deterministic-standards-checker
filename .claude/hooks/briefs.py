#!/usr/bin/env python3
# python-kind: script
"""Say whether a path is an agent's brief in the main checkout.

This is part of the hook guard.py, and is loaded by it. An agent that
works in a git worktree may read exactly one kind of file outside it:
`.agent/briefs/NAME.md` in the main checkout, where the orchestrator
wrote its brief. The main checkout is found from the worktree's own
.git file and its commondir, with no command run. It imports nothing
but the standard library.

Usage:
    python3 -B .claude/hooks/briefs.py ROOT PATH

Exit codes:
    0  PATH is a brief that a worktree at ROOT may read.
    1  it is not.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

ENCODING = "utf-8"
GIT = ".git"
GITDIR = "gitdir:"
COMMONDIR = "commondir"
BRIEFS = (".agent", "briefs")
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.md$")


def worktree_of(cwd: Path, root: Path) -> Path:
    """Find the checkout a call is made in.

    The hook runs from the main checkout, but an agent in a worktree
    under .claude/worktrees/ is fenced into that worktree.

    Args:
        cwd: The working folder of the call.
        root: The root of the checkout the hook runs from.

    Returns:
        The worktree that holds cwd, or root.
    """
    base = root / ".claude" / "worktrees"
    here = cwd.resolve()
    for parent in (here, *here.parents):
        if parent.parent == base.resolve():
            return parent
    return root


def main_checkout(root: Path) -> Path | None:
    """Find the main checkout of a worktree.

    Args:
        root: The root of the checkout the hook runs in.

    Returns:
        The main checkout, or nothing if root is not a linked worktree
        or its .git file cannot be read.
    """
    marker = root / GIT
    if not marker.is_file():
        return None
    try:
        text = marker.read_text(encoding=ENCODING).strip()
        if not text.startswith(GITDIR):
            return None
        own = Path(text[len(GITDIR):].strip())
        common = own / (own / COMMONDIR).read_text(encoding=ENCODING).strip()
    except (OSError, UnicodeDecodeError):
        return None
    return common.resolve().parent


def is_brief(path: Path, root: Path) -> bool:
    """Say whether a path is a brief a worktree at root may read.

    Args:
        path: The path, already resolved.
        root: The root of the checkout the hook runs in.

    Returns:
        True only for a Markdown file with a plain name directly in
        .agent/briefs/ of the main checkout.
    """
    main = main_checkout(root)
    if main is None or not NAME.match(path.name):
        return False
    return path.parent == main.joinpath(*BRIEFS).resolve()


def main(argv: list[str] | None = None) -> int:
    """Answer for the command line.

    Args:
        argv: The root and the path.

    Returns:
        0 if the path is a brief, otherwise 1.
    """
    given = sys.argv[1:] if argv is None else argv
    root, path = (Path(name).resolve() for name in given)
    return int(not is_brief(path, root))


if __name__ == "__main__":
    sys.exit(main())
