#!/usr/bin/env python3
# python-kind: script
"""Compare what the trial built with the original Python DOC rules.

Usage:
    python3 -B docs/flavour-builds/phase-t-trial/score_trial.py TREE

TREE is the implementer's finished worktree in the trial copy. Run it
from the main repository, where the originals are. Three answers are
printed as JSON:

    new_code_on_original_samples
        Pass bar 2: the trial's checker on the original golden samples.
    original_code_on_new_samples
        Pass bar 3: the original checker on the trial's golden samples.
    corpus
        Where the two checkers' DOC findings differ on the original
        corpus.

Nothing in the repository or in TREE is changed. Pass TREE as this
repository to dry-run it: everything must then agree.

Exit codes:
    0  both checkers agree on everything.
    1  there is at least one difference.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
SECONDS = 600
EXIT_OK = 0
EXIT_DIFFERENT = 1
RULES = [f"PYT-DOC-{number:03}" for number in range(1, 9)]
FAMILY = "PYT-DOC-"
PYTHON = "python"
PACKAGE = "python/pythoncheck"
GOLDEN = "python/testdata/golden"
CORPUS = "python/corpus"
INTERPRETER = "python3.12"


def combine(package_of: Path, samples_of: Path, into: Path) -> None:
    """Put one tree's checker beside another tree's golden samples.

    Args:
        package_of: The repository whose checker is used.
        samples_of: The repository whose samples are used.
        into: The new folder.
    """
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(package_of / PACKAGE, into / PACKAGE, ignore=ignore)
    for rule in RULES:
        name = f"{GOLDEN}/{rule}"
        shutil.copytree(samples_of / name, into / name, ignore=ignore)


def differences(tree: Path) -> dict[str, object]:
    """Run each rule's samples in a tree and keep what fails.

    Args:
        tree: A folder made by `combine`.

    Returns:
        For each rule with a failing sample, what `golden_one` said.
    """
    found: dict[str, object] = {}
    for rule in RULES:
        command = [sys.executable, "-B", "-m", "tools.agent_tools.golden_one",
                   PYTHON, rule, "--root", str(tree)]
        done = subprocess.run(
            command, cwd=ROOT, capture_output=True, text=True, check=False,
            timeout=SECONDS,
        )
        if done.returncode != EXIT_OK:
            found[rule] = failing(done.stdout, done.stderr)
    return found


def failing(output: str, errors: str) -> object:
    """Pick the failing samples out of one `golden_one` run.

    Args:
        output: Its standard output.
        errors: Its standard error.

    Returns:
        The samples that did not pass, or the message if it did not run.
    """
    if not output:
        return errors.strip()
    samples = json.loads(output)["samples"]
    return [sample for sample in samples if not sample["passed"]]


def corpus_findings(repository: Path) -> dict[str, list[str]]:
    """List the DOC findings of a repository's checker on the corpus.

    Args:
        repository: The repository whose checker is run.

    Returns:
        For each corpus file with a DOC finding, the findings.
    """
    folder = ROOT / CORPUS
    files = sorted(str(path) for path in folder.rglob("*.py"))
    command = [INTERPRETER, "-B", "-m", "pythoncheck", "check", "--root",
               str(folder), "--format", "json", *files]
    done = subprocess.run(
        command, cwd=repository / PYTHON, capture_output=True, text=True,
        check=False, timeout=SECONDS,
    )
    found = {}
    for file in json.loads(done.stdout)["files"]:
        doc = [
            f"{item['rule']} {item['location']['line']}:"
            f"{item['location']['column']}"
            for item in file["findings"] if item["rule"].startswith(FAMILY)
        ]
        if doc:
            found[file["path"]] = sorted(doc)
    return found


def compare_corpus(tree: Path) -> dict[str, object]:
    """Compare the two checkers' DOC findings on the original corpus.

    Args:
        tree: The trial's repository.

    Returns:
        The number of files with a finding, and each file that differs.
    """
    original, trial = corpus_findings(ROOT), corpus_findings(tree)
    differ = {
        name: {
            "original": original.get(name, []), "trial": trial.get(name, []),
        }
        for name in sorted(set(original) | set(trial))
        if original.get(name) != trial.get(name)
    }
    return {"files_with_doc_findings": len(original), "differences": differ}


def main(argv: Sequence[str] | None = None) -> int:
    """Score the tree that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Score the trial.")
    parser.add_argument("tree", type=Path)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    tree = arguments.tree.resolve()
    with tempfile.TemporaryDirectory() as folder:
        first, second = Path(folder) / "a", Path(folder) / "b"
        combine(tree, ROOT, first)
        combine(ROOT, tree, second)
        report = {
            "new_code_on_original_samples": differences(first),
            "original_code_on_new_samples": differences(second),
            "corpus": compare_corpus(tree),
        }
    print(json.dumps(report, indent=2, sort_keys=True))
    same = not (report["new_code_on_original_samples"]
                or report["original_code_on_new_samples"]
                or report["corpus"]["differences"])
    return EXIT_OK if same else EXIT_DIFFERENT


if __name__ == "__main__":
    sys.exit(main())
