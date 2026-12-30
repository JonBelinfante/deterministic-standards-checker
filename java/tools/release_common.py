# python-kind: library
"""What the release tools share: the root, the error and git."""

__all__ = [
    "ENCODING",
    "NEWLINE",
    "ROOT",
    "ReleaseError",
    "git",
    "read",
    "reference_files",
]

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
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


def git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """Run git in a folder and keep what it says.

    Args:
        root: The folder.
        *arguments: The arguments of git.

    Returns:
        The finished process.
    """
    return subprocess.run(
        ["git", "-C", str(root), *arguments],
        capture_output=True,
        text=True,
        check=False,
        timeout=GIT_SECONDS,
    )


def reference_files(folder: Path, suffix: str) -> list[str]:
    """List the reference files below a folder.

    Args:
        folder: The root of the reference files.
        suffix: The file suffix, with its dot.

    Returns:
        The paths relative to the folder, with `/`, in order.
    """
    return sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*" + suffix)
    )
