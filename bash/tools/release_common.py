# python-kind: library
"""What the release tools share: the root, the error and git."""

from __future__ import annotations

__all__ = ["ENCODING", "NEWLINE", "REPO", "ROOT", "ReleaseError", "git",
           "read", "write"]

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
ENCODING = "utf-8"
NEWLINE = "\n"
GIT_SECONDS = 60


class ReleaseError(Exception):
    """Something is wrong, and nothing was written or published."""


def read(root: Path, relative: str) -> str:
    """Read a text file of the project.

    Args:
        root: The project folder.
        relative: The path of the file below it.

    Returns:
        The text.
    """
    return (root / relative).read_text(encoding=ENCODING)


def write(path: Path, text: str) -> None:
    """Write a text file with line feeds, whatever the platform.

    Args:
        path: The file.
        text: The text.
    """
    with path.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(text)


def git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """Run git in a folder and keep what it says.

    Args:
        root: The folder.
        *arguments: The arguments of git.

    Returns:
        The finished process.
    """
    return subprocess.run(["git", "-C", str(root), *arguments],
                          capture_output=True, text=True, check=False,
                          timeout=GIT_SECONDS)
