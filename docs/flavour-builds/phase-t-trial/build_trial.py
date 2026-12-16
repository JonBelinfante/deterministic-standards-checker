#!/usr/bin/env python3
# python-kind: script
"""Build the throwaway copy of the repository for the Phase T trial.

Usage:
    python3 -B docs/flavour-builds/phase-t-trial/build_trial.py FOLDER

FOLDER must not exist. It gets the tracked files of HEAD, without
everything that shows how the Python DOC rules are implemented, as a new
git repository with one commit on main and the branch build/python
checked out.

Exit codes:
    0  the copy was built.
    1  FOLDER exists, or a command failed.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENCODING = "utf-8"
SECONDS = 300
EXIT_OK = 0
EXIT_FAILED = 1
FAMILY = "PYT-DOC-"
GIT = "git"
QUIET = "--quiet"

# A path is removed when it shows how a DOC fault is found or where it
# is reported. A file that only names a rule or states its text stays.
REMOVED = {
    "python/pythoncheck/rules/docstrings.py": "the rule code",
    "python/tests/test_rules_docstrings.py": "the rules' tests",
    "python/corpus": "records the DOC findings on whole files",
    "python/tests/test_corpus.py": "tests the record above",
    "python/tools/fixer": "its docstring parser is most of DOC-004 to 007",
    "python/tests/fixer": "tests the fixer",
    "python/docs/design": "readings and notes on how DOC was built",
    "python/docs/releases": "describe DOC behaviour as it was changed",
    "python/CHANGELOG.md": "describes DOC behaviour as it was changed",
    "docs/flavour-builds": "the baseline quotes the rule code",
}
REMOVED_GLOBS = {
    "python/tools/clauses/doc_00*.py": "the clause lists to be rewritten",
    "python/testdata/golden/PYT-DOC-*": "the samples to be rewritten",
}
RULES = "python/pythoncheck/data/rules.json"
APPROVED = "python/docs/rules-approved.json"
REGISTRY = "python/pythoncheck/rules/registry.py"
COMFORT_TEST = "python/tests/test_comfort.py"
SNAPSHOT_TEST = """    def test_the_verdict_is_the_recorded_snapshot(self):
        out = _run("--format", "json")[1]
        recorded = (COMFORT / "expected.json").read_text(encoding="utf-8")
        self.assertEqual(out, recorded)

"""
SETTINGS = ".claude/settings.json"
PLUGINS_OFF = (
    "bash-standard@bashcheck", "compose-standard@composecheck",
    "dockerfile-standard@dockerfilecheck", "python-standard@pythoncheck",
)


def run(folder: Path, *command: str) -> None:
    """Run a command and stop if it fails.

    Args:
        folder: Where to run it.
        *command: The command and its arguments.
    """
    subprocess.run(list(command), cwd=folder, check=True, timeout=SECONDS)


def export(folder: Path) -> None:
    """Put the tracked files of HEAD into a new folder.

    Args:
        folder: The folder to create.
    """
    folder.mkdir(parents=True)
    archive = folder / ".head.tar"
    run(ROOT, GIT, "archive", "--output", str(archive), "HEAD")
    shutil.unpack_archive(archive, folder, format="tar")
    archive.unlink()


def remove(folder: Path) -> None:
    """Delete what would give the answers away.

    Args:
        folder: The copy.
    """
    paths = [folder / name for name in REMOVED]
    for pattern in REMOVED_GLOBS:
        paths += sorted(folder.glob(pattern))
    for path in paths:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()


def edit(path: Path, old: str, new: str) -> None:
    """Replace text in a file, and fail if it is not there.

    Args:
        path: The file.
        old: The text to replace.
        new: The text to put there.

    Raises:
        ValueError: The text is not in the file.
    """
    text = path.read_text(encoding=ENCODING)
    if old not in text:
        message = f"text to replace not found in {path}"
        raise ValueError(message)
    path.write_text(text.replace(old, new), encoding=ENCODING)


def unbuild(folder: Path) -> None:
    """Take the DOC rules out of the checker, keeping their texts.

    Args:
        folder: The copy.
    """
    rules = folder / RULES
    shutil.copyfile(rules, folder / APPROVED)
    data = json.loads(rules.read_text(encoding=ENCODING))
    data["rules"] = [
        rule for rule in data["rules"] if not rule["id"].startswith(FAMILY)
    ]
    text = json.dumps(data, indent=2, ensure_ascii=False)
    rules.write_text(f"{text}\n", encoding=ENCODING)
    edit(folder / REGISTRY, "    docstrings,\n", "")
    edit(folder / COMFORT_TEST, SNAPSHOT_TEST, "")


def configure(folder: Path) -> None:
    """Add the runbook and the settings the trial session needs.

    Args:
        folder: The copy.
    """
    path = folder / SETTINGS
    settings = json.loads(path.read_text(encoding=ENCODING))
    settings["worktree"] = {"baseRef": "head"}
    settings["enabledPlugins"] = dict.fromkeys(PLUGINS_OFF, False)
    text = json.dumps(settings, indent=2)
    path.write_text(f"{text}\n", encoding=ENCODING)
    shutil.copyfile(HERE / "runbook.md", folder / "TRIAL.md")


def commit(folder: Path) -> None:
    """Make the copy a repository with one commit and a build branch.

    Args:
        folder: The copy.
    """
    run(folder, GIT, "init", QUIET, "--initial-branch", "main")
    run(folder, GIT, "add", ".")
    run(folder, GIT, "commit", QUIET, "-m",
        "Starting tree for the rule-loop trial")
    run(folder, GIT, "switch", QUIET, "--create", "build/python")


def main(argv: Sequence[str] | None = None) -> int:
    """Build the copy in the folder that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Build the trial copy.")
    parser.add_argument("folder", type=Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    folder = arguments.folder.resolve()
    if folder.exists():
        print(f"{folder} exists: delete it first", file=sys.stderr)
        return EXIT_FAILED
    export(folder)
    remove(folder)
    unbuild(folder)
    configure(folder)
    commit(folder)
    print(folder)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
