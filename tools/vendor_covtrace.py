#!/usr/bin/env python3
# python-kind: script
"""Copy covtrace into vendor/ and record where it came from.

Usage:
    python3 tools/vendor_covtrace.py PATH_TO_CHECKOUT

covtrace is the coverage tool, kept in its own repository. The checkout
must be clean. The copy is the folder `covtrace/` and nothing else. The
file `SOURCE` beside it names the repository, the commit, the version
and the SHA-256 of every file, and tools/test_vendored.py checks the
copy against it with no network. To change the tool, change it in its
repository, commit there, and run this again. It uses the standard
library only.

Exit codes:
    0  the copy was made.
    1  the checkout has changes that are not committed.
    2  a usage error.
"""

from __future__ import annotations

from collections.abc import Sequence
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "vendor" / "python_code_coverage_check"
REPOSITORY = "https://github.com/JonBelinfante/python_code_coverage_check"
ENCODING = "utf-8"
NEWLINE = "\n"
PACKAGE = "covtrace"
GIT_SECONDS = 120
SHORT = 12
EXIT_OK = 0
EXIT_DIRTY = 1
EXIT_USAGE = 2


class VendorError(Exception):
    """The checkout cannot be read."""


def digest(path: Path) -> str:
    """Hash a file.

    Args:
        path: The file.

    Returns:
        The SHA-256, in hexadecimal.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files_of(folder: Path) -> list[str]:
    """List the Python files of the copied package.

    Args:
        folder: The folder that holds the package.

    Returns:
        The paths relative to the folder, with `/`, in a fixed order.
    """
    return sorted(
        path.relative_to(folder).as_posix()
        for path in (folder / PACKAGE).rglob("*.py")
        if "__pycache__" not in path.parts
    )


def git(checkout: Path, *arguments: str) -> str:
    """Run git in the checkout.

    Args:
        checkout: The folder of the checkout.
        *arguments: The arguments of git.

    Returns:
        What it printed, without the end.

    Raises:
        VendorError: Git failed.
    """
    done = subprocess.run(
        ["git", "-C", str(checkout), *arguments], capture_output=True,
        text=True, check=False, timeout=GIT_SECONDS,
    )
    if done.returncode != 0:
        raise VendorError(
            f"git {' '.join(arguments)} failed in {checkout}: "
            f"{done.stderr.strip()}"
        )
    return done.stdout.strip()


def version_of(checkout: Path) -> str:
    """Read the version of the package.

    Args:
        checkout: The folder of the checkout.

    Returns:
        The version in `covtrace/__init__.py`.
    """
    text = (checkout / PACKAGE / "__init__.py").read_text(encoding=ENCODING)
    return next(line.split('"')[1] for line in text.splitlines()
                if line.startswith("__version__"))


def source_text(folder: Path, commit: str, version: str) -> str:
    """Write the SOURCE file.

    Args:
        folder: The folder that holds the copy.
        commit: The commit that was copied.
        version: The version of the package.

    Returns:
        The text of the file.
    """
    lines = [f"repository: {REPOSITORY}", f"commit: {commit}",
             f"version: {version}", ""]
    lines += [f"{digest(folder / name)}  {name}"
              for name in files_of(folder)]
    return NEWLINE.join(lines) + NEWLINE


def vendor(checkout: Path) -> int:
    """Copy the package and record its source.

    Args:
        checkout: The folder of the checkout.

    Returns:
        The exit code.
    """
    if git(checkout, "status", "--porcelain"):
        print(f"{checkout} has changes that are not committed: "
              "commit them there first", file=sys.stderr)
        return EXIT_DIRTY
    commit, version = git(checkout, "rev-parse", "HEAD"), version_of(checkout)
    shutil.rmtree(TARGET, ignore_errors=True)
    shutil.copytree(checkout / PACKAGE, TARGET / PACKAGE,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    text = source_text(TARGET, commit, version)
    with (TARGET / "SOURCE").open("w", encoding=ENCODING,
                                  newline=NEWLINE) as handle:
        handle.write(text)
    print(f"vendored covtrace {version} at commit {commit[:SHORT]} "
          f"({len(files_of(TARGET))} files) into "
          "vendor/python_code_coverage_check")
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Vendor the checkout that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = sys.argv[1:] if argv is None else list(argv)
    if len(arguments) != 1:
        print("usage: vendor_covtrace.py PATH_TO_CHECKOUT", file=sys.stderr)
        return EXIT_USAGE
    return vendor(Path(arguments[0]))


if __name__ == "__main__":
    sys.exit(main())
