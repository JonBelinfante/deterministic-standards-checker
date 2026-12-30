#!/usr/bin/env python3
# python-kind: script
"""Build the release pack that goes on the GitHub Release.

Usage:
    python3.12 -B -m tools.release_pack --version X.Y.Z [--out DIR]

It needs docs/releases/X.Y.Z.md, which tools.bump_version writes, and
the build in DIR: the checker, its checksum and the plugin archive.
It writes, in DIR:
    release-pack-X.Y.Z.md     the release record with the checksums, the
                              commit, the tag and the machine that built
                              it
    comfort-trail-X.Y.Z.json  the verdict (JSON) on the reference files

The binaries are not kept in git. This pack is how a release is told
apart from the next. Run it from `java/`.

Exit codes:
    0  the pack was written.
    1  something is missing and no pack was written.
"""

__all__ = [
    "CHECKER",
    "CHECKSUM",
    "CHECK_SECONDS",
    "COMFORT",
    "EXIT_OK",
    "EXIT_PROBLEM",
    "SUFFIX",
    "TRAIL_TAIL",
    "build",
    "build_facts",
    "built_files",
    "main",
    "pack_text",
    "sha256_of",
    "write_trail",
]

import argparse
import hashlib
from pathlib import Path
import platform
import subprocess
import sys

from tools.bump_version import TAG_PREFIX
from tools.release_common import (
    ENCODING,
    NEWLINE,
    ROOT,
    ReleaseError,
    git,
    reference_files,
)

EXIT_OK = 0
EXIT_PROBLEM = 1
CHECKER = "javacheck.pyz"
CHECKSUM = CHECKER + ".sha256"
COMFORT = "testdata/comfort"
SUFFIX = ".java"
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
    """Keep the verdict on the reference files.

    Args:
        root: The project folder.
        target: The file to write.

    Raises:
        ReleaseError: The reference files do not conform.
    """
    comfort = root / COMFORT
    names = reference_files(comfort, SUFFIX)
    done = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "javacheck",
            "check",
            "--root",
            str(comfort),
            "--format",
            "json",
            *names,
        ],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
        timeout=CHECK_SECONDS,
    )
    if done.returncode != 0:
        message = (
            "the reference files do not conform, so there is no "
            f"trail to keep:\n{done.stdout[-TRAIL_TAIL:]}"
        )
        raise ReleaseError(message)
    target.write_text(done.stdout, encoding=ENCODING, newline=NEWLINE)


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
    rows = NEWLINE.join(
        f"| `{name}` | `{digest}` |" for name, digest in facts["files"]
    )
    return (
        record.rstrip(NEWLINE) + "\n\n## The build\n\n"
        f"- Tag: `{TAG_PREFIX}{version}`\n"
        f"- Commit: `{facts['commit'] or 'unknown'}`\n"
        f"- Built with Python {facts['python']} on {facts['platform']}\n\n"
        "| File | SHA-256 |\n|---|---|\n" + rows + "\n\n"
        f"Only `{CHECKER}` is reproducible: another machine must get the "
        "same checksum, and `java-release.yml` checks that on a clean "
        "runner. The plugin archive is not byte-reproducible; its "
        "checksum says which file this record describes.\n"
    )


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
    needed = [
        out / CHECKER,
        out / CHECKSUM,
        out / f"java-standard-plugin-{version}.tar.gz",
    ]
    missing = [str(path) for path in needed if not path.is_file()]
    if missing:
        message = "not built yet: " + ", ".join(missing)
        raise ReleaseError(message)
    return needed


def build_facts(root: Path, needed: list[Path]) -> dict[str, object]:
    """Gather what only the build knows.

    Args:
        root: The project folder.
        needed: The built files, with the checksum files among them.

    Returns:
        The name and checksum of each file, the commit, the Python
        version and the platform.
    """
    files = [
        (path.name, sha256_of(path))
        for path in needed
        if path.suffix != ".sha256"
    ]
    commit = git(root, "rev-parse", "HEAD").stdout.strip()
    return {
        "files": files,
        "commit": commit,
        "python": platform.python_version(),
        "platform": platform.platform(),
    }


def build(
    root: Path, version: str, out: Path, records: Path | None = None
) -> list[Path]:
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
    facts = build_facts(root, built_files(out, version))
    trail = out / f"comfort-trail-{version}.json"
    write_trail(root, trail)
    pack = out / f"release-pack-{version}.md"
    pack.write_text(
        pack_text(record_path.read_text(encoding=ENCODING), version, facts),
        encoding=ENCODING,
        newline=NEWLINE,
    )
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
