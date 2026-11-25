"""Check, build, tag and publish a Dockerfile release: the checker, its plugin and the release pack (Dockerfile decision 007).

    python3 -B -m tools.release --tag dockerfile-vX.Y.Z [--dry-run]

Run from the docker/ folder, on main, clean and pushed. It checks the version places agree, runs `make py-release` (the whole
test pyramid), builds the plugin archive and the release pack, and, unless --dry-run, tags, pushes the tag and creates the
GitHub Release with `gh`. Needs git, gh (logged in), make and python3. dockerfile-release.yml then rebuilds the checker on a clean
runner and compares the checksum.
"""
import argparse
import os
import re
import subprocess
import sys
import tarfile

from tools import bump_version, release_pack

DOCKER_DIR = bump_version.DOCKER_DIR
TAG_PATTERN = re.compile(r"^dockerfile-v(\d+\.\d+\.\d+)$")
BRANCH = os.environ.get("RELEASE_BRANCH", "main")
REMOTE = os.environ.get("RELEASE_REMOTE", "origin")


class Problem(Exception):
    """A step failed; nothing was tagged or published after it."""


def run(command: list, cwd: str = DOCKER_DIR, capture: bool = False) -> str:
    done = subprocess.run(command, cwd=cwd, capture_output=capture, text=True, check=False)
    if done.returncode != 0:
        raise Problem(f"{' '.join(command)} failed" + (f":\n{done.stdout}{done.stderr}" if capture else ""))
    return done.stdout.strip() if capture else ""


def version_of(tag: str) -> str:
    match = TAG_PATTERN.match(tag)
    if match is None:
        raise Problem(f"the tag must be dockerfile-v and a version such as dockerfile-v0.2.0, got: {tag}")
    return match.group(1)


def check_versions(tag: str, root: str = DOCKER_DIR) -> None:
    wanted = version_of(tag)
    problems = bump_version.check(root)
    if problems:
        raise Problem("the places that state the version disagree:\n  " + "\n  ".join(problems))
    if bump_version.current_version(root) != wanted:
        raise Problem(f"dockerfilecheck/version.py says {bump_version.current_version(root)}, not {wanted}")


def check_git_state(tag: str) -> None:
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture=True)
    if branch != BRANCH:
        raise Problem(f"on branch {branch}, not {BRANCH}")
    if run(["git", "status", "--porcelain"], capture=True):
        raise Problem("there are uncommitted changes")
    run(["git", "fetch", "--quiet", REMOTE])
    if run(["git", "rev-parse", "HEAD"], capture=True) != run(["git", "rev-parse", f"{REMOTE}/{BRANCH}"], capture=True):
        raise Problem(f"HEAD is not the same as {REMOTE}/{BRANCH}: push or pull first")
    if subprocess.run(["git", "rev-parse", "--quiet", "--verify", f"refs/tags/{tag}"], cwd=DOCKER_DIR,
                      capture_output=True, check=False).returncode == 0:
        raise Problem(f"the tag {tag} already exists here")
    if run(["git", "ls-remote", "--tags", REMOTE, f"refs/tags/{tag}"], capture=True):
        raise Problem(f"the tag {tag} already exists on {REMOTE}")


def archive_plugin(version: str, out: str = "dist") -> str:
    """The plugin marketplace (dist/plugin) as a tar.gz with a fixed order of members."""
    path = os.path.join(out, f"dockerfile-standard-plugin-{version}.tar.gz")
    with tarfile.open(os.path.join(DOCKER_DIR, path), "w:gz") as tar:
        source = os.path.join(DOCKER_DIR, out, "plugin")
        for folder, dirs, names in os.walk(source):
            dirs.sort()
            for name in sorted(names):
                full = os.path.join(folder, name)
                tar.add(full, arcname=os.path.relpath(full, source), recursive=False)
        tar.add(os.path.join(DOCKER_DIR, os.pardir, "LICENSE"), arcname="LICENSE")
        tar.add(os.path.join(DOCKER_DIR, os.pardir, "NOTICE"), arcname="NOTICE")
    return path


def release(tag: str, dry_run: bool) -> None:
    version = version_of(tag)
    if not os.path.isfile(os.path.join(DOCKER_DIR, "dockerfilecheck", "version.py")):
        raise Problem("run this from the docker/ folder")
    print(f"checking that the versions say {version}")
    check_versions(tag)
    print(f"checking the git state on {BRANCH}")
    check_git_state(tag)
    print("running the whole test pyramid (make py-release)")
    run(["make", "py-release"])
    archive = archive_plugin(version)
    print("building the release pack")
    for path in release_pack.build(DOCKER_DIR, version, os.path.join(DOCKER_DIR, "dist")):
        print(path)
    if dry_run:
        print(f"dry run: {tag} not tagged, pushed or published")
        return
    with open(os.path.join(DOCKER_DIR, "dist", "dockerfilecheck.pyz.sha256"), encoding="utf-8") as f:
        digest = f.read().split()[0]
    print(f"tagging {tag} (dockerfilecheck.pyz SHA-256 {digest})")
    run(["git", "tag", "-a", tag, "-m", f"Dockerfile checker {version}"])
    run(["git", "push", REMOTE, tag])
    run(["gh", "release", "create", tag, "--title", f"Dockerfile checker {version}",
         "--notes", f"dockerfilecheck.pyz SHA-256: {digest}", "dist/dockerfilecheck.pyz", "dist/dockerfilecheck.pyz.sha256", archive,
         f"dist/release-pack-{version}.md", f"dist/comfort-trail-{version}.json", os.path.join("..", "LICENSE"), os.path.join("..", "NOTICE")])


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="release", description=__doc__.split("\n")[0])
    parser.add_argument("--tag", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        release(args.tag, args.dry_run)
    except (Problem, release_pack.Problem, bump_version.Problem) as problem:
        print(f"release: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
