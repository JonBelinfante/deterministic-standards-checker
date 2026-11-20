"""Raise the version everywhere it is written, roll the CHANGELOG, and write the release record (decision 022).

    python3 -B -m tools.bump_version --version X.Y.Z [--date YYYY-MM-DD]     make the change (no commit)
    python3 -B -m tools.bump_version --version X.Y.Z --dry-run                show what would change, change nothing
    python3 -B -m tools.bump_version --check                                  say whether every place holds the current version

Run from the bash/ folder, on a clean tree. Nothing is written unless every place matches exactly as expected, so a
half-finished bump cannot happen. The tool never commits and never tags: review the diff, then use tools/release.py.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

BASH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASH_DIR)
VERSION = r"(\d+\.\d+\.\d+)"
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December")

# Every place that states the current version: (file, pattern whose second group is the version, how many matches).
# A statement about a past release does not belong here. Each must match exactly, or the tool stops.
PLACES = [
    ("bash/bashcheck/version.py", r'(VERSION = ")' + VERSION + '(")', 1),
    ("bash/plugin/.claude-plugin/plugin.json", r'("version": ")' + VERSION + '(")', 1),
    ("README.md", r"(bash-check )" + VERSION + r"( \|)", 1),
    ("README.md", r"(\| Latest release \| `v)" + VERSION + "(`)", 1),
    ("CLAUDE.md", r"(Version )" + VERSION + "(, Bash standard version)", 1),
    ("bash/README.md", r"(?m)^(Version )" + VERSION + "( ·)", 1),
    ("bash/docs/design/bash-checker-solution-design.md", r"(bash-check )" + VERSION + r"( \|)", 1),
    ("bash/docs/design/bash-checker-solution-design.md", r'("checkerVersion": ")' + VERSION + '(")', 1),
    ("bash/docs/design/bash-checker-solution-design.md", r'("checkerVersion":")' + VERSION + '(")', 1),
]
CHANGELOG = "bash/CHANGELOG.md"
RELEASES = "bash/docs/releases"


class Problem(Exception):
    """Something is wrong, and nothing was written."""


def read(root: str, relative: str) -> str:
    with open(os.path.join(root, relative), encoding="utf-8") as f:
        return f.read()


def as_tuple(version: str) -> tuple:
    return tuple(int(part) for part in version.split("."))


def current_version(root: str) -> str:
    match = re.search(r'VERSION = "' + VERSION + '"', read(root, "bash/bashcheck/version.py"))
    if match is None:
        raise Problem("bash/bashcheck/version.py has no VERSION")
    return match.group(1)


def check(root: str = REPO) -> list:
    """Every place that does not state the current version, or the CHANGELOG heading that is missing."""
    current = current_version(root)
    problems = []
    for relative, pattern, count in PLACES:
        found = [m.group(2) for m in re.finditer(pattern, read(root, relative))]
        if len(found) != count:
            problems.append(f"{relative}: expected {count} match(es) of {pattern!r}, found {len(found)}")
        problems += [f"{relative}: says {v}, not {current}" for v in found if v != current]
    if not re.search(r"(?m)^## " + re.escape(current) + r"\b", read(root, CHANGELOG)):
        problems.append(f"{CHANGELOG}: no heading for {current}")
    return problems


def long_date(iso: str) -> str:
    day = datetime.date.fromisoformat(iso)
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def roll_changelog(text: str, new: str, iso: str) -> tuple:
    """The CHANGELOG with `## Unreleased` turned into the new release, and the text that was under it."""
    headings = list(re.finditer(r"(?m)^## .*$", text))
    unreleased = [h for h in headings if h.group(0) == "## Unreleased"]
    if len(unreleased) != 1:
        raise Problem(f"{CHANGELOG} needs exactly one '## Unreleased' section, found {len(unreleased)}")
    if any(re.match(r"## " + re.escape(new) + r"\b", h.group(0)) for h in headings):
        raise Problem(f"{CHANGELOG} already has a heading for {new}")
    start = unreleased[0]
    following = [h for h in headings if h.start() > start.start()]
    body = text[start.end(): following[0].start() if following else len(text)].strip("\n")
    if not body.strip() or body.strip() == "Nothing yet.":
        raise Problem(f"{CHANGELOG} has nothing under '## Unreleased' to release")
    rolled = text[: start.start()] + f"## Unreleased\n\nNothing yet.\n\n## {new} ({long_date(iso)})" + text[start.end():]
    return rolled, body


def decisions_since(root: str, tag: str) -> list:
    """The decision notes added since the previous release's tag, as (file name, title)."""
    if not tag:
        return []
    out = subprocess.run(["git", "-C", root, "diff", "--name-only", "--diff-filter=A", f"{tag}..HEAD", "--", "bash/docs/decisions"],
                         capture_output=True, text=True, check=False).stdout.split()
    found = []
    for relative in sorted(out):
        title = read(root, relative).split("\n", 1)[0].lstrip("# ").strip()
        found.append((os.path.basename(relative), title))
    return found


def facts(root: str) -> dict:
    with open(os.path.join(root, "bash/bashcheck/data/rules.json"), encoding="utf-8") as f:
        data = json.load(f)
    clauses = 0
    golden = os.path.join(root, "bash/testdata/golden")
    for name in os.listdir(golden):
        path = os.path.join(golden, name, "clauses.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                clauses += sum(1 for line in f if line.strip())
    return {"standard": data["standard"]["version"], "constitution": data["constitutionVersion"],
            "rules": len(data["rules"]), "clauses": clauses}


def record(new: str, iso: str, previous: str, body: str, numbers: dict, decisions: list) -> str:
    """The release record kept in git (docs/releases/X.Y.Z.md): what is known before the release is built."""
    lines = [f"# Release {new}", "", f"Date: {long_date(iso)}. Previous release: {previous or 'none'}.", "",
             f"Checker {new} · Bash standard version {numbers['standard']} · constitution version {numbers['constitution']} · "
             f"{numbers['rules']} rules · {numbers['clauses']:,} clauses · {numbers['tests']:,} tests.", "",
             "## What changed (from the CHANGELOG)", "", body.strip(), "", f"## Decisions since {previous or 'the start'}", ""]
    lines += [f"- [{title}](../decisions/{name})" for name, title in decisions] or ["- None."]
    lines += ["", "## What the release carries", "",
              f"`bashcheck.pyz` and `bashcheck.pyz.sha256`, `bash-standard-plugin-{new}.tar.gz`, and the release pack: "
              f"`release-pack-{new}.md` (this record with the checksums, the commit, the tag and the machine that built it) and "
              f"`comfort-trail-{new}.jsonl` (what every rule did on the five reference scripts). They are on the GitHub Release, "
              "not in git: the checksums depend on the build.", "",
              "## How it is checked", "",
              "`tools/release.py` runs the tests and the reference scripts, builds the checker and the plugin, tags, and creates the "
              "Release. `release.yml` then rebuilds on a clean runner and checks that the checksum in the Release equals its own. "
              "See `docs/releasing.md`.", ""]
    return "\n".join(lines)


def count_tests(root: str) -> int:
    import unittest
    here = os.getcwd()
    os.chdir(os.path.join(root, "bash"))
    sys.path.insert(0, os.getcwd())
    try:
        return unittest.defaultTestLoader.discover("tests", top_level_dir=".").countTestCases()
    finally:
        sys.path.pop(0)
        os.chdir(here)


def previous_tag(root: str) -> str:
    out = subprocess.run(["git", "-C", root, "describe", "--tags", "--abbrev=0"], capture_output=True, text=True, check=False)
    return out.stdout.strip() if out.returncode == 0 else ""


def plan(root: str, new: str, iso: str, tests: int, tag: str) -> dict:
    """The new text of every file the bump changes, keyed by path; raises Problem if anything is not as expected."""
    if not re.fullmatch(VERSION, new):
        raise Problem(f"the version must be three numbers such as 0.4.0, got: {new}")
    current = current_version(root)
    if as_tuple(new) <= as_tuple(current):
        raise Problem(f"{new} is not higher than the current version {current}")
    problems = check(root)
    if problems:
        raise Problem("the places that state the version already disagree:\n  " + "\n  ".join(problems))
    changes = {}
    for relative, pattern, _ in PLACES:
        text = changes.get(relative, read(root, relative))
        changes[relative] = re.sub(pattern, lambda m: m.group(1) + new + m.group(3), text)
    changes[CHANGELOG], body = roll_changelog(read(root, CHANGELOG), new, iso)
    path = f"{RELEASES}/{new}.md"
    if os.path.exists(os.path.join(root, path)):
        raise Problem(f"{path} already exists")
    numbers = dict(facts(root), tests=tests)
    changes[path] = record(new, iso, tag, body, numbers, decisions_since(root, tag))
    return changes


def write_all(root: str, changes: dict) -> None:
    """Write every file or none: each goes to a temporary name first, and they are renamed into place only when all are written."""
    written = []
    try:
        for relative, text in changes.items():
            target = os.path.join(root, relative)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target + ".bump", "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            written.append(target)
    except OSError:
        for target in written:
            os.remove(target + ".bump")
        raise
    for target in written:
        os.replace(target + ".bump", target)


def clean_tree(root: str) -> bool:
    out = subprocess.run(["git", "-C", root, "status", "--porcelain"], capture_output=True, text=True, check=False)
    return out.returncode == 0 and not out.stdout.strip()


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="bump_version", description=__doc__.split("\n")[0])
    parser.add_argument("--version")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.check:
            problems = check(REPO)
            print("\n".join(problems) if problems else f"every place states {current_version(REPO)}")
            return 1 if problems else 0
        if not args.version:
            parser.error("--version is required (or --check)")
        if not args.dry_run and not clean_tree(REPO):
            raise Problem("the working tree is not clean: commit or stash first, so the bump is a change of its own")
        changes = plan(REPO, args.version, args.date, count_tests(REPO), previous_tag(REPO))
    except Problem as problem:
        print(f"bump_version: {problem}", file=sys.stderr)
        return 1
    for relative in sorted(changes):
        print(("would change " if args.dry_run else "changed ") + relative)
    if not args.dry_run:
        try:
            write_all(REPO, changes)
        except OSError as error:
            print(f"bump_version: nothing was changed: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
