"""AC18: a change to a golden result needs a changelog entry. Fail when a pull request changes a file under a flavour's
testdata/golden/ and does not change that flavour's CHANGELOG.md.

    python3 tools/changelog_check.py [--base origin/main]

It compares the files changed between the base and the current commit (git diff --name-only BASE...HEAD). Each flavour has its own
changelog: bash/, docker-compose/, docker/ and python/. A change that only touches a CHANGELOG, or none of the golden folders, passes.
Standard library only. Exit 0 passes, 1 a changelog is missing, 2 git failed.
"""
import argparse
import subprocess
import sys

FLAVOURS = ("bash", "docker-compose", "docker", "python")


def problems(changed: list) -> list:
    """One message for each flavour whose golden results changed and whose CHANGELOG.md did not."""
    found = []
    for flavour in FLAVOURS:
        golden = [name for name in changed if name.startswith(f"{flavour}/testdata/golden/")]
        if golden and f"{flavour}/CHANGELOG.md" not in changed:
            found.append(f"{flavour}: {len(golden)} golden file(s) changed (first: {golden[0]}) but {flavour}/CHANGELOG.md did not")
    return found


def changed_files(base: str) -> list:
    done = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or "git diff failed")
    return done.stdout.split()


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="changelog_check", description=__doc__.split("\n")[0])
    parser.add_argument("--base", default="origin/main")
    args = parser.parse_args(argv)
    try:
        changed = changed_files(args.base)
    except RuntimeError as error:
        print(f"changelog_check: {error}", file=sys.stderr)
        return 2
    found = problems(changed)
    for line in found:
        print(f"changelog_check: {line}")
    print(f"changelog_check: {len(changed)} changed file(s), " + ("a changelog entry is missing" if found else "every golden change has its changelog entry"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
