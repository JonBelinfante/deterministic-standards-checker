#!/usr/bin/env python3
# python-kind: script
"""Build the release pack that goes on the GitHub Release.

Usage:
    python3 -B -m tools.release_pack --version X.Y.Z [--out DIR]

It needs docs/releases/X.Y.Z.md, which tools.bump_version writes, and
the build in DIR: the checker, its checksum and the plugin archive.
It writes, in DIR:
    release-pack-X.Y.Z.md     the release record with the checksums, the
                              commit, the tag and the machine that built
                              it
    comfort-trail-X.Y.Z.jsonl  what every rule did on the reference
                               scripts

The binaries are not kept in git. This pack is how a release is told
apart from the next. Run it from `bash/`.

Exit codes:
    0  the pack was written.
    1  something is missing and no pack was written.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import platform
import subprocess
import sys

from tools.release_common import (
    ENCODING, NEWLINE, ROOT, ReleaseError, git, write,
)

EXIT_OK = 0
EXIT_PROBLEM = 1
TAG_PREFIX = "v"
CHECKER = "bashcheck.pyz"
CHECKSUM = CHECKER + ".sha256"
COMFORT = "testdata/comfort"
SUFFIX = ".sh"
CHECK_SECONDS = 120
TRAIL_TAIL = 1500


def sha256_of(path: Path) -> str:
    """Hash a file.

    Args:
        path: The file.

    Returns:
        The SHA-256, in hexadecimal.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_trail(root: Path, target: Path) -> None:
    """Keep what every rule did on the reference scripts.

    Args:
        root: The project folder.
        target: The file to write.

    Raises:
        ReleaseError: The reference scripts do not conform.
    """
    comfort = root / COMFORT
    scripts = sorted(str(path) for path in comfort.glob("*" + SUFFIX))
    done = subprocess.run(
        [sys.executable, "-B", "-m", "bashcheck", "check", "--root",
         str(comfort), "--trail", str(target), *scripts],
        cwd=root, capture_output=True, text=True, check=False,
        timeout=CHECK_SECONDS)
    if done.returncode != 0:
        message = ("the reference scripts do not conform, so there is no "
                   f"trail to keep:\n{done.stdout[-TRAIL_TAIL:]}")
        raise ReleaseError(message)


def pack_text(record: str, version: str, facts: dict[str, object]) -> str:
    """Join the record and what only the build knows.

    Args:
        record: The release record.
        version: The version.
        facts: The commit, the Python version, the platform and the
            name and checksum of each file.

    Returns:
        The text of the pack.
    """
    rows = NEWLINE.join(f"| `{name}` | `{digest}` |"
                        for name, digest in facts["files"])
    return (
        record.rstrip(NEWLINE) + "\n\n## The build\n\n"
        f"- Tag: `{TAG_PREFIX}{version}`\n"
        f"- Commit: `{facts['commit'] or 'unknown'}`\n"
        f"- Built with Python {facts['python']} on {facts['platform']}; "
        f"Bash {facts['bash'] or 'unknown'}\n\n"
        "| File | SHA-256 |\n|---|---|\n" + rows + "\n\n"
        f"Only `{CHECKER}` is reproducible (decision 013): another "
        "machine must get the same checksum, and `release.yml` checks "
        "that on a clean runner. The plugin archive is not "
        "byte-reproducible; its "
        "checksum says which file this record describes. Check a "
        "download with `check.py --verify SHA256`.\n")


def bash_version(root: Path) -> str:
    """Ask Bash for its version.

    Args:
        root: The folder to run in.

    Returns:
        The version, or an empty string when Bash does not say.
    """
    done = subprocess.run(
        ["bash", "-c", 'printf %s "$BASH_VERSION"'], cwd=root,
        capture_output=True, text=True, check=False,
        timeout=CHECK_SECONDS)
    return done.stdout.strip() if done.returncode == 0 else ""


def built_files(out: Path, version: str) -> list[Path]:
    """Find the files that must be built before the pack is.

    Args:
        out: The folder of the build.
        version: The version.

    Returns:
        The checker, its checksum and the plugin archive.

    Raises:
        ReleaseError: One of them is missing.
    """
    needed = [out / CHECKER, out / CHECKSUM,
              out / f"bash-standard-plugin-{version}.tar.gz"]
    missing = [str(path) for path in needed if not path.is_file()]
    if missing:
        message = "not built yet: " + ", ".join(missing)
        raise ReleaseError(message)
    return needed


def build(root: Path, version: str, out: Path,
          records: Path | None = None) -> list[Path]:
    """Write the pack and the trail.

    Args:
        root: The project folder.
        version: The version.
        out: The folder of the build, and of the pack.
        records: The folder of the release records, when it is not
            `docs/releases`.

    Returns:
        The pack and the trail.

    Raises:
        ReleaseError: The record or a built file is missing, or the
            reference files do not conform.
    """
    folder = records or root / "docs" / "releases"
    record_path = folder / f"{version}.md"
    if not record_path.is_file():
        message = f"{record_path} is missing: run tools.bump_version first"
        raise ReleaseError(message)
    needed = built_files(out, version)
    files = [(path.name, sha256_of(path)) for path in needed
             if path.suffix != ".sha256"]
    commit = git(root, "rev-parse", "HEAD").stdout.strip()
    facts = {"files": files, "commit": commit,
             "python": platform.python_version(),
             "platform": platform.platform(), "bash": bash_version(root)}
    trail = out / f"comfort-trail-{version}.jsonl"
    write_trail(root, trail)
    pack = out / f"release-pack-{version}.md"
    write(pack, pack_text(record_path.read_text(encoding=ENCODING),
                          version, facts))
    return [pack, trail]


def main() -> int:
    """Build the pack that the command line asks for.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="release_pack")
    parser.add_argument("--version", required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    arguments = parser.parse_args()
    try:
        for path in build(ROOT, arguments.version, arguments.out):
            print(path)
    except ReleaseError as error:
        print(f"release_pack: {error}", file=sys.stderr)
        return EXIT_PROBLEM
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
