"""Check, build, tag and publish a Bash release: the checker, its plugin and the release pack (Bash decision 026).

    python3 -B -m tools.release --tag vX.Y.Z [--dry-run] [--install-plugin]

Run from the bash/ folder, on main, clean and pushed. It checks the version places agree, requires a passed CI run on this commit (it ran line and branch coverage at 100 per cent), runs `make py-gate` (tests, the
reference scripts, the build and the release check), builds the checker and the plugin, packs the plugin archive and the release pack, and, unless --dry-run, tags, pushes the tag
and creates the GitHub Release with `gh`. --install-plugin also installs the plugin into Claude Code afterwards. Needs git, gh
(logged in), make and python3. release.yml then rebuilds the checker on a clean runner and compares the checksum.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tarfile

from tools import bump_version, plugin_install, release_pack

BASH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG_PATTERN = re.compile(r"^v(\d+\.\d+\.\d+)$")
BRANCH = os.environ.get("RELEASE_BRANCH", "main")
REMOTE = os.environ.get("RELEASE_REMOTE", "origin")


class Problem(Exception):
    """A step failed; nothing was tagged or published after it."""


def run(command: list, capture: bool = False) -> str:
    done = subprocess.run(command, cwd=BASH_DIR, capture_output=capture, text=True, check=False)
    if done.returncode != 0:
        raise Problem(f"{' '.join(command)} failed" + (f":\n{done.stdout}{done.stderr}" if capture else ""))
    return done.stdout.strip() if capture else ""


def version_of(tag: str) -> str:
    match = TAG_PATTERN.match(tag)
    if match is None:
        raise Problem(f"the tag must be v and a version such as v1.2.3, got: {tag}")
    return match.group(1)


def check_versions(tag: str) -> None:
    wanted = version_of(tag)
    problems = bump_version.check()
    if problems:
        raise Problem("the places that state the version disagree:\n  " + "\n  ".join(problems))
    current = bump_version.current_version(bump_version.REPO)
    if current != wanted:
        raise Problem(f"bashcheck/version.py says {current}, not {wanted}")


def check_git_state(tag: str) -> None:
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture=True)
    if branch != BRANCH:
        raise Problem(f"on branch {branch}, not {BRANCH}")
    if run(["git", "status", "--porcelain"], capture=True):
        raise Problem("there are uncommitted changes")
    run(["git", "fetch", "--quiet", REMOTE])
    if run(["git", "rev-parse", "HEAD"], capture=True) != run(["git", "rev-parse", f"{REMOTE}/{BRANCH}"], capture=True):
        raise Problem(f"HEAD is not the same as {REMOTE}/{BRANCH}: push or pull first")
    if subprocess.run(["git", "rev-parse", "--quiet", "--verify", f"refs/tags/{tag}"], cwd=BASH_DIR,
                      capture_output=True, check=False).returncode == 0:
        raise Problem(f"the tag {tag} already exists here")
    if run(["git", "ls-remote", "--tags", REMOTE, f"refs/tags/{tag}"], capture=True):
        raise Problem(f"the tag {tag} already exists on {REMOTE}")


def check_ci_proof() -> None:
    """Coverage is not run again here: the CI run on main for this commit must have passed, and it ran line and branch
    coverage at 100 per cent (Bash decision 027, item 9)."""
    head = run(["git", "rev-parse", "HEAD"], capture=True)
    runs = json.loads(run(["gh", "run", "list", "--workflow", "ci.yml", "--branch", BRANCH, "--commit", head,
                           "--event", "push", "--json", "status,conclusion", "--limit", "5"], capture=True) or "[]")
    if not any(r["status"] == "completed" and r["conclusion"] == "success" for r in runs):
        raise Problem(f"no passed CI run on {BRANCH} for commit {head[:10]}: wait for it, or run `make py-release` here")


def archive_plugin(version: str, out: str = "dist") -> str:
    """The plugin marketplace (dist/plugin) as a tar.gz with a fixed order of members."""
    path = os.path.join(out, f"bash-standard-plugin-{version}.tar.gz")
    with tarfile.open(os.path.join(BASH_DIR, path), "w:gz") as tar:
        source = os.path.join(BASH_DIR, out, "plugin")
        for folder, dirs, names in os.walk(source):
            dirs.sort()
            for name in sorted(names):
                full = os.path.join(folder, name)
                tar.add(full, arcname=os.path.relpath(full, source), recursive=False)
        tar.add(os.path.join(BASH_DIR, os.pardir, "LICENSE"), arcname="LICENSE")
        tar.add(os.path.join(BASH_DIR, os.pardir, "NOTICE"), arcname="NOTICE")
    return path


def release(tag: str, dry_run: bool, install: bool) -> None:
    version = version_of(tag)
    if not os.path.isfile(os.path.join(BASH_DIR, "bashcheck", "version.py")):
        raise Problem("run this from the bash/ folder")
    print(f"checking that the versions say {version}")
    check_versions(tag)
    print(f"checking the git state on {BRANCH}")
    check_git_state(tag)
    print("checking that CI passed on this commit, coverage included")
    check_ci_proof()
    print("running the gate without coverage (make py-gate)")
    run(["make", "py-gate"])

    archive = archive_plugin(version)
    print("building the release pack")
    for path in release_pack.build(BASH_DIR, version, os.path.join(BASH_DIR, "dist")):
        print(path)
    if dry_run:
        print(f"dry run: {tag} not tagged, pushed or published")
    else:
        with open(os.path.join(BASH_DIR, "dist", "bashcheck.pyz.sha256"), encoding="utf-8") as f:
            digest = f.read().split()[0]
        print(f"tagging {tag} (bashcheck.pyz SHA-256 {digest})")
        run(["git", "tag", "-a", tag, "-m", f"Bash checker {version}"])
        run(["git", "push", REMOTE, tag])
        run(["gh", "release", "create", tag, "--title", version, "--notes", f"bashcheck.pyz SHA-256: {digest}",
             "dist/bashcheck.pyz", "dist/bashcheck.pyz.sha256", archive, f"dist/release-pack-{version}.md",
             f"dist/comfort-trail-{version}.jsonl", os.path.join("..", "LICENSE"), os.path.join("..", "NOTICE")])
    if install:
        plugin_install.install()


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="release", description=__doc__.split("\n")[0])
    parser.add_argument("--tag", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--install-plugin", action="store_true")
    args = parser.parse_args(argv)
    try:
        release(args.tag, args.dry_run, args.install_plugin)
    except (Problem, release_pack.Problem, bump_version.Problem, plugin_install.Problem) as problem:
        print(f"release: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
