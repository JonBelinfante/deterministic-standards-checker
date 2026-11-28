"""Raise the Dockerfile checker's version everywhere it is written, roll the CHANGELOG, and write the release record
(Dockerfile decision 007; the same method as the Bash flavour, with its own copy, decision 001).

    python3 -B -m tools.bump_version --version X.Y.Z [--date YYYY-MM-DD]     make the change (no commit)
    python3 -B -m tools.bump_version --version X.Y.Z --dry-run                show what would change, change nothing
    python3 -B -m tools.bump_version --check                                  say whether every place holds the current version
    python3 -B -m tools.bump_version --version X.Y.Z --first                  the first release: date the CHANGELOG heading, keep the version

Run from the docker/ folder, on a clean tree. Nothing is written unless every place matches exactly as expected. The tool
never commits and never tags: review the diff, then use tools/release.py.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

DOCKER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = r"(\d+\.\d+\.\d+)"
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December")

# Every place that states the current version: (file relative to docker/, pattern whose second group is the version,
# how many matches). A statement about a past release does not belong here.
PLACES = [
    ("dockerfilecheck/version.py", r'(__version__ = ")' + VERSION + '(")', 1),
    ("plugin/.claude-plugin/plugin.json", r'("version": ")' + VERSION + '(")', 1),
    ("testdata/comfort/expected.json", r'("checkerVersion": ")' + VERSION + '(")', 1),
]
# What the root README says about this flavour (it sits outside this folder). The release table also states the date, in
# group 4 (group 3 is what comes before it, group 5 after).
README_PLACES = [
    ("../README.md", r"(`dockerfile-v)" + VERSION + r"(` \(Dockerfile standard version)", 1),
    ("../README.md", r"(dockerfilecheck )" + VERSION + "(; constitution)", 1),
    ("../README.md", r"(\| Dockerfile \| `dockerfile-v)" + VERSION + r"(` \()(\d+ \w+ \d{4})(\))", 1),
]
CHANGELOG = "CHANGELOG.md"
RELEASES = "docs/releases"
TAG_PREFIX = "dockerfile-v"


class Problem(Exception):
    """Something is wrong, and nothing was written."""


def read(root: str, relative: str) -> str:
    with open(os.path.join(root, relative), encoding="utf-8") as f:
        return f.read()


def as_tuple(version: str) -> tuple:
    return tuple(int(part) for part in version.split("."))


def current_version(root: str) -> str:
    match = re.search(r'__version__ = "' + VERSION + '"', read(root, "dockerfilecheck/version.py"))
    if match is None:
        raise Problem("dockerfilecheck/version.py has no release version (a -dev suffix is not a release)")
    return match.group(1)


def check(root: str = DOCKER_DIR, first: bool = False) -> list:
    """Every place that does not state the current version, or the CHANGELOG heading that is missing. The root README's places
    are skipped for a first release: its text is written by hand once (before it, the README says "in preparation")."""
    current = current_version(root)
    problems = []
    for relative, pattern, count in PLACES + ([] if first else README_PLACES):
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


def rewrite(text: str, pattern: str, new: str, iso: str) -> str:
    """The text with the version in every match of the pattern replaced; a dated place (five groups) gets the date too."""
    def swap(match):
        head = match.group(1) + new + match.group(3)
        return head if match.lastindex == 3 else head + long_date(iso) + match.group(5)
    return re.sub(pattern, swap, text)


def date_first_heading(text: str, new: str, iso: str) -> tuple:
    """The CHANGELOG with the heading of a first release dated, and the text under it (a first release has no Unreleased)."""
    pattern = r"(?m)^## " + re.escape(new) + r" \(in preparation[^)]*\)$"
    if len(re.findall(pattern, text)) != 1:
        raise Problem(f"{CHANGELOG} needs exactly one '## {new} (in preparation ...)' heading for a first release")
    rolled = re.sub(pattern, f"## {new} ({long_date(iso)})", text)
    headings = list(re.finditer(r"(?m)^## .*$", rolled))
    start = [h for h in headings if h.group(0).startswith(f"## {new} (")][0]
    later = [h for h in headings if h.start() > start.start()]
    return rolled, rolled[start.end(): later[0].start() if later else len(rolled)].strip("\n")


def roll_changelog(text: str, new: str, iso: str) -> tuple:
    """The CHANGELOG with `## Unreleased` turned into the new release, and the text that was under it."""
    headings = list(re.finditer(r"(?m)^## .*$", text))
    start = _unreleased_heading(headings, new)
    following = [h for h in headings if h.start() > start.start()]
    body = text[start.end(): following[0].start() if following else len(text)].strip("\n")
    if not body.strip() or body.strip() == "Nothing yet.":
        raise Problem(f"{CHANGELOG} has nothing under '## Unreleased' to release")
    rolled = text[: start.start()] + f"## Unreleased\n\nNothing yet.\n\n## {new} ({long_date(iso)})" + text[start.end():]
    return rolled, body


def _unreleased_heading(headings: list, new: str):
    """The one `## Unreleased` heading; refused when there is not exactly one or the new version already has a heading."""
    unreleased = [h for h in headings if h.group(0) == "## Unreleased"]
    if len(unreleased) != 1:
        raise Problem(f"{CHANGELOG} needs exactly one '## Unreleased' section, found {len(unreleased)}")
    if any(re.match(r"## " + re.escape(new) + r"\b", h.group(0)) for h in headings):
        raise Problem(f"{CHANGELOG} already has a heading for {new}")
    return unreleased[0]


def decisions_since(root: str, tag: str) -> list:
    """The decision notes added since the previous release's tag, as (file name, title)."""
    if not tag:
        return []
    out = subprocess.run(["git", "-C", root, "diff", "--name-only", "--diff-filter=A", f"{tag}..HEAD", "--", os.path.join(root, "docs/decisions")],
                         capture_output=True, text=True, check=False).stdout.split()
    top = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                         check=False).stdout.strip()
    found = []
    for relative in sorted(out):
        with open(os.path.join(top, relative), encoding="utf-8") as f:
            title = f.read().split("\n", 1)[0].lstrip("# ").strip()
        found.append((os.path.basename(relative), title))
    return found


def facts(root: str) -> dict:
    with open(os.path.join(root, "dockerfilecheck/data/rules.json"), encoding="utf-8") as f:
        data = json.load(f)
    clauses = 0
    golden = os.path.join(root, "testdata/golden")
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
             f"Checker {new} · Dockerfile standard version {numbers['standard']} · constitution version {numbers['constitution']} · "
             f"{numbers['rules']} rules · {numbers['clauses']:,} clauses · {numbers['tests']:,} tests.", "",
             "## What changed (from the CHANGELOG)", "", body.strip(), "", f"## Decisions since {previous or 'the start'}", ""]
    lines += [f"- [{title}](../decisions/{name})" for name, title in decisions] or ["- None."]
    lines += ["", "## What the release carries", "",
              f"`dockerfilecheck.pyz` and `dockerfilecheck.pyz.sha256`, `dockerfile-standard-plugin-{new}.tar.gz`, and the release pack: "
              f"`release-pack-{new}.md` (this record with the checksums, the commit, the tag and the machine that built it) and "
              f"`comfort-trail-{new}.json` (the verdict on the reference Dockerfile files). They are on the GitHub Release, "
              "not in git: the checksums depend on the build.", "",
              "## How it is checked", "",
              "`tools/release.py` runs the whole test pyramid (`make py-release`), builds the checker and the plugin, tags, and "
              "creates the Release. `dockerfile-release.yml` then rebuilds on a clean runner and checks that the checksum in the "
              "Release equals its own. See `docs/releasing.md`.", ""]
    return "\n".join(lines)


def count_tests(root: str) -> int:
    import unittest
    here = os.getcwd()
    os.chdir(root)
    sys.path.insert(0, os.getcwd())
    try:
        return unittest.defaultTestLoader.discover("tests", top_level_dir=".").countTestCases()
    finally:
        sys.path.pop(0)
        os.chdir(here)


def previous_tag(root: str) -> str:
    out = subprocess.run(["git", "-C", root, "describe", "--tags", "--abbrev=0", "--match", TAG_PREFIX + "*"],
                         capture_output=True, text=True, check=False)
    return out.stdout.strip() if out.returncode == 0 else ""


def plan(root: str, new: str, iso: str, tests: int, tag: str, first: bool = False) -> dict:
    """The new text of every file the bump changes, keyed by path; raises Problem if anything is not as expected.

    A first release (first=True) keeps the version the files already state: it dates the CHANGELOG heading and writes the record."""
    _validate(root, new, tag, first)
    changes, body = _replacements(root, new, iso, first)
    path = f"{RELEASES}/{new}.md"
    if os.path.exists(os.path.join(root, path)):
        raise Problem(f"{path} already exists")
    numbers = dict(facts(root), tests=tests)
    changes[path] = record(new, iso, tag, body, numbers, decisions_since(root, tag))
    return changes


def _validate(root: str, new: str, tag: str, first: bool) -> None:
    """The version is three numbers, comes in the right order, and every place that states it agrees."""
    if not re.fullmatch(VERSION, new):
        raise Problem(f"the version must be three numbers such as 0.2.0, got: {new}")
    _validate_order(new, current_version(root), tag, first)
    problems = check(root, first)
    if problems:
        raise Problem("the places that state the version already disagree:\n  " + "\n  ".join(problems))


def _validate_order(new: str, current: str, tag: str, first: bool) -> None:
    if first and (new != current or tag):
        raise Problem(f"--first is for the first release: the version must be the current {current}, and no earlier release may exist"
                      + (f" (found {tag})" if tag else ""))
    if not first and as_tuple(new) <= as_tuple(current):
        raise Problem(f"{new} is not higher than the current version {current}")


def _replacements(root: str, new: str, iso: str, first: bool) -> tuple:
    """(the new text of the CHANGELOG and, unless this is a first release, of each place; the text released)."""
    changes = {}
    if first:
        changes[CHANGELOG], body = date_first_heading(read(root, CHANGELOG), new, iso)
        return changes, body
    for relative, pattern, _ in PLACES + README_PLACES:
        text = changes.get(relative, read(root, relative))
        changes[relative] = rewrite(text, pattern, new, iso)
    changes[CHANGELOG], body = roll_changelog(read(root, CHANGELOG), new, iso)
    return changes, body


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
    out = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", ".", "../README.md"], capture_output=True, text=True, check=False)
    return out.returncode == 0 and not out.stdout.strip()


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="bump_version", description=__doc__.split("\n")[0])
    parser.add_argument("--version")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--first", action="store_true", help="the first release: date the CHANGELOG heading, keep the version")
    args = parser.parse_args(argv)
    try:
        if args.check:
            return _report_check(DOCKER_DIR)
        changes = _planned_changes(parser, args, DOCKER_DIR)
    except Problem as problem:
        print(f"bump_version: {problem}", file=sys.stderr)
        return 1
    for relative in sorted(changes):
        print(("would change " if args.dry_run else "changed ") + relative)
    if not args.dry_run:
        try:
            write_all(DOCKER_DIR, changes)
        except OSError as error:
            print(f"bump_version: nothing was changed: {error}", file=sys.stderr)
            return 1
    return 0


def _report_check(root: str) -> int:
    """`--check`: say whether every place states the current version."""
    problems = check(root)
    print("\n".join(problems) if problems else f"every place states {current_version(root)}")
    return 1 if problems else 0


def _planned_changes(parser, args, root: str) -> dict:
    """The changes the arguments ask for; the tree must be clean unless this is a dry run."""
    if not args.version:
        parser.error("--version is required (or --check)")
    if not args.dry_run and not clean_tree(root):
        raise Problem("the working tree is not clean: commit or stash first, so the bump is a change of its own")
    return plan(root, args.version, args.date, count_tests(root), previous_tag(root), args.first)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
