#!/usr/bin/env python3
# python-kind: script
"""Check, build, tag and publish a Java checker release.

Usage:
    python3.12 -B -m tools.release --tag java-vX.Y.Z [--dry-run]

Run it from `java/`, on main, clean and pushed. It checks that the
version places agree, runs `make py-release` (the whole test pyramid),
builds the plugin archive and the release pack and, unless `--dry-run`,
tags, pushes the tag and creates the GitHub Release with `gh`. It needs
git, gh (logged in), make and python3. `java-release.yml` then
rebuilds the checker on a clean runner and compares the checksum.
Before it tags, it compares the checksum with the one that the
last green `java-test.yml` run made for the same commit, and refuses
when they differ.

Exit codes:
    0  the release was made, or the dry run passed.
    1  a step failed, and nothing was tagged after it.
"""

__all__ = [
    "BRANCH",
    "CHECKER",
    "DIST",
    "EXIT_OK",
    "EXIT_PROBLEM",
    "GIT",
    "LICENCE_FILES",
    "REMOTE",
    "REV_PARSE",
    "STEP_SECONDS",
    "TAG_PATTERN",
    "archive_plugin",
    "check_git_state",
    "check_versions",
    "main",
    "publish",
    "release",
    "run",
    "tag_exists",
    "version_of",
]

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

from tools import bump_version, release_ci, release_pack
from tools.release_common import ENCODING, ROOT, ReleaseError

EXIT_OK = 0
EXIT_PROBLEM = 1
TAG_PATTERN = re.compile(r"^java-v(\d+\.\d+\.\d+)$")
BRANCH = os.environ.get("RELEASE_BRANCH", "main")
REMOTE = os.environ.get("RELEASE_REMOTE", "origin")
STEP_SECONDS = 3600
CHECKER = release_pack.CHECKER
DIST = "dist"
GIT = "git"
REV_PARSE = "rev-parse"
LICENCE_FILES = ("LICENSE", "NOTICE")


def run(command: list[str], *, capture: bool = False, cwd: Path = ROOT) -> str:
    """Run a command, and refuse if it fails.

    Args:
        command: The command and its arguments.
        capture: Whether to keep what it prints.
        cwd: The folder to run it in.

    Returns:
        What it printed, when `capture` is set, and an empty string
        otherwise.

    Raises:
        ReleaseError: The command failed.
    """
    done = subprocess.run(
        command,
        cwd=cwd,
        capture_output=capture,
        text=True,
        check=False,
        timeout=STEP_SECONDS,
    )
    if done.returncode != 0:
        detail = f":\n{done.stdout}{done.stderr}" if capture else ""
        message = f"{' '.join(command)} failed{detail}"
        raise ReleaseError(message)
    return done.stdout.strip() if capture else ""


def version_of(tag: str) -> str:
    """Read the version from a tag.

    Args:
        tag: A tag such as `java-v1.0.0`.

    Returns:
        The version.

    Raises:
        ReleaseError: The tag is not of that form.
    """
    match = TAG_PATTERN.match(tag)
    if match is None:
        message = (
            "the tag must be java-v and a version such as "
            f"java-v0.2.0, got: {tag}"
        )
        raise ReleaseError(message)
    return match.group(1)


def check_versions(tag: str, root: Path = ROOT) -> None:
    """Refuse a tag that does not match the version places.

    Args:
        tag: The tag.
        root: The project folder.

    Raises:
        ReleaseError: The places disagree, or they do not say the
            version of the tag.
    """
    wanted = version_of(tag)
    problems = bump_version.check(root)
    if problems:
        listing = "\n  ".join(problems)
        message = f"the places that state the version disagree:\n  {listing}"
        raise ReleaseError(message)
    current = bump_version.current_version(root)
    if current != wanted:
        message = f"javacheck/version.py says {current}, not {wanted}"
        raise ReleaseError(message)


def tag_exists(tag: str) -> bool:
    """Say whether the tag exists in this repository.

    Args:
        tag: The tag.

    Returns:
        True when it does.
    """
    done = subprocess.run(
        [GIT, REV_PARSE, "--quiet", "--verify", f"refs/tags/{tag}"],
        cwd=ROOT,
        capture_output=True,
        check=False,
        timeout=STEP_SECONDS,
    )
    return done.returncode == 0


def check_git_state(tag: str) -> None:
    """Refuse a repository that is not ready for a release.

    Args:
        tag: The tag that will be made.

    Raises:
        ReleaseError: Not on the branch, not clean, not in step with the
            remote, or the tag exists.
    """
    branch = run([GIT, REV_PARSE, "--abbrev-ref", "HEAD"], capture=True)
    if branch != BRANCH:
        message = f"on branch {branch}, not {BRANCH}"
        raise ReleaseError(message)
    if run([GIT, "status", "--porcelain"], capture=True):
        message = "there are uncommitted changes"
        raise ReleaseError(message)
    run([GIT, "fetch", "--quiet", REMOTE])
    here = run([GIT, REV_PARSE, "HEAD"], capture=True)
    there = run([GIT, REV_PARSE, f"{REMOTE}/{BRANCH}"], capture=True)
    if here != there:
        message = f"HEAD is not the same as {REMOTE}/{BRANCH}: push or pull"
        raise ReleaseError(message)
    if tag_exists(tag):
        message = f"the tag {tag} already exists here"
        raise ReleaseError(message)
    remote = [GIT, "ls-remote", "--tags", REMOTE, f"refs/tags/{tag}"]
    if run(remote, capture=True):
        message = f"the tag {tag} already exists on {REMOTE}"
        raise ReleaseError(message)


def archive_plugin(version: str, out: str = DIST) -> Path:
    """Pack the plugin marketplace with a fixed order of members.

    Args:
        version: The version.
        out: The build folder, below the project folder.

    Returns:
        The path of the archive.
    """
    path = ROOT / out / f"java-standard-plugin-{version}.tar.gz"
    source = ROOT / out / "plugin"
    with tarfile.open(path, "w:gz") as archive:
        for member in sorted(source.rglob("*")):
            if member.is_file():
                archive.add(
                    member, arcname=member.relative_to(source), recursive=False
                )
        for name in LICENCE_FILES:
            archive.add(ROOT.parent / name, arcname=name)
    return path


def publish(tag: str, version: str, archive: Path) -> None:
    """Tag, push and create the GitHub Release.

    Args:
        tag: The tag.
        version: The version.
        archive: The plugin archive.
    """
    checksum = (
        (ROOT / DIST / release_pack.CHECKSUM)
        .read_text(encoding=ENCODING)
        .split()[0]
    )
    print(f"tagging {tag} ({CHECKER} SHA-256 {checksum})")
    run([GIT, "tag", "-a", tag, "-m", f"Java checker {version}"])
    run([GIT, "push", REMOTE, tag])
    files = [
        f"{DIST}/{CHECKER}",
        f"{DIST}/{release_pack.CHECKSUM}",
        str(archive),
        f"{DIST}/release-pack-{version}.md",
        f"{DIST}/comfort-trail-{version}.json",
        *(f"../{name}" for name in LICENCE_FILES),
    ]
    run(
        [
            "gh",
            "release",
            "create",
            tag,
            "--title",
            f"Java checker {version}",
            "--notes",
            f"{CHECKER} SHA-256: {checksum}",
            *files,
        ]
    )


def release(tag: str, *, dry_run: bool) -> None:
    """Make the release, or rehearse it.

    Args:
        tag: The tag.
        dry_run: Stop before the tag is made.

    Raises:
        ReleaseError: A step failed.
    """
    version = version_of(tag)
    if not (ROOT / "javacheck" / "version.py").is_file():
        message = "run this from the java/ folder"
        raise ReleaseError(message)
    print(f"checking that the versions say {version}")
    check_versions(tag)
    print(f"checking the git state on {BRANCH}")
    check_git_state(tag)
    print("running the whole test pyramid (make py-release)")
    run(["make", "py-release"])
    archive = archive_plugin(version)
    print("building the release pack")
    for path in release_pack.build(ROOT, version, ROOT / DIST):
        print(path)
    print("comparing the checksum with the CI build of this commit")
    with tempfile.TemporaryDirectory() as folder:
        release_ci.check_against_ci(
            ROOT / DIST / release_pack.CHECKSUM, Path(folder), run
        )
    if dry_run:
        print(f"dry run: {tag} not tagged, pushed or published")
        return
    publish(tag, version, archive)


def main() -> int:
    """Make the release that the command line asks for.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog=Path(__file__).stem)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args()
    try:
        release(arguments.tag, dry_run=arguments.dry_run)
    except ReleaseError as error:
        print(f"release: {error}", file=sys.stderr)
        return EXIT_PROBLEM
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
