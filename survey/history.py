# python-kind: library
"""Survey the same paths at two commits and compare them.

Each commit's files are taken with `git archive` into a folder that is
removed afterwards. Nothing in the repository or its working tree is
changed, and the code of the commits is read, never run.
"""

__all__ = ["as_json", "as_markdown", "extract", "survey_both"]

from collections import Counter
from collections.abc import Callable, Sequence
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

from survey import __version__
from survey.report import (
    LINES,
    PER_THOUSAND,
    TOTAL,
    Survey,
    decimal,
    document,
    summary,
    tenths,
)

GIT_SECONDS = 120
COMPARED = (
    ("files", "Files"),
    ("text_lines", "Lines"),
    ("lines", "Code lines"),
    ("repeated_within_percent", "Repeated in package %"),
    ("repeated_across_percent", "Repeated only across packages %"),
    ("unused_definitions", "Definitions nothing uses"),
    ("test_only", "Definitions only tests use"),
    ("unused_parameters", "Unused parameters"),
    ("unreachable", "Unreachable statements"),
    ("findings_per_kloc", "Standard findings per 1,000 code lines"),
    ("findings_unused_per_kloc", "Unused-code findings per 1,000"),
    ("findings_performance_per_kloc", "Performance findings per 1,000"),
    ("findings_idiom_per_kloc", "Idiom findings per 1,000"),
    ("candidates_per_kloc", "Candidates per 1,000"),
)


def extract(
    repo: Path, revision: str, paths: Sequence[str], target: Path
) -> None:
    """Write the files of some paths at one commit into a folder.

    Args:
        repo: The repository.
        revision: The commit.
        paths: The paths to take.
        target: The folder to write into.
    """
    command = ["git", "-C", str(repo), "archive", "--format=tar", revision,
               "--", *paths]
    archive = subprocess.run(
        command, capture_output=True, check=True, timeout=GIT_SECONDS
    )
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as bundle:
        bundle.extractall(target, filter="data")


def survey_both(
    repo: Path,
    revisions: tuple[str, str],
    paths: Sequence[str],
    survey: Callable[[Path], Survey],
) -> tuple[Survey, Survey]:
    """Survey the same paths at two commits.

    Args:
        repo: The repository.
        revisions: The commit before and the commit after.
        paths: Every path the survey reads.
        survey: Surveys the files under a root.

    Returns:
        The survey before and the survey after.
    """
    found = []
    for revision in revisions:
        with tempfile.TemporaryDirectory() as folder:
            extract(repo, revision, paths, Path(folder))
            found.append(survey(Path(folder)))
    return found[0], found[1]


def as_json(before: Survey, after: Survey) -> str:
    """Give the summaries of both surveys as JSON.

    Args:
        before: The survey of the commit before.
        after: The survey of the commit after.

    Returns:
        The JSON text, with sorted keys and a final newline.
    """
    document = {
        "tool": "survey",
        "version": __version__,
        "before": summary(before),
        "after": summary(after),
    }
    return json.dumps(document, indent=2, sort_keys=True) + "\n"


def change(old: object, new: object) -> str:
    """Give the change between two values of a metric.

    Args:
        old: The value before, an int or text with one decimal place.
        new: The value after.

    Returns:
        The signed difference, in the form of the values.
    """
    if isinstance(old, int) and isinstance(new, int):
        return f"{new - old:+d}"
    difference = in_tenths(new) - in_tenths(old)
    sign = "-" if difference < 0 else "+"
    return sign + decimal(abs(difference))


def in_tenths(value: object) -> int:
    """Read a value written with one decimal place as tenths.

    Args:
        value: Text such as `12.5`.

    Returns:
        The value in tenths, such as 125.
    """
    whole, _, tenth = str(value).partition(".")
    return int(whole + tenth)


def as_markdown(
    before: Survey, after: Survey, revisions: tuple[str, str], title: str
) -> str:
    """Give the comparison of two surveys in Markdown.

    Args:
        before: The survey of the commit before.
        after: The survey of the commit after.
        revisions: The two commits, as given.
        title: The heading of the document.

    Returns:
        The Markdown text, with a final newline.
    """
    old, new = summary(before)[TOTAL], summary(after)[TOTAL]
    lines = [
        f"# {title}",
        "",
        f"Survey version {__version__}. Before: `{revisions[0]}`. "
        f"After: `{revisions[1]}`.",
        "",
        "| Measure | Before | After | Change |",
        "|---|---|---|---|",
    ]
    lines.extend(
        f"| {head} | {old[key]} | {new[key]} | {change(old[key], new[key])} |"
        for key, head in COMPARED
    )
    sizes = (int(str(old[LINES])), int(str(new[LINES])))
    lines += family_table(before, after, sizes)
    return document(lines)


def family_table(
    before: Survey, after: Survey, code_lines: tuple[int, int]
) -> list[str]:
    """Compare the findings of the standard by rule family.

    Args:
        before: The survey of the commit before.
        after: The survey of the commit after.
        code_lines: The code lines before and after.

    Returns:
        The lines of a table of findings per 1,000 code lines for each
        family, the most found before first.
    """
    old = Counter(family(item.rule) for item in before.findings)
    new = Counter(family(item.rule) for item in after.findings)
    ordered = sorted(set(old) | set(new), key=lambda name: (-old[name], name))
    lines = [
        "",
        "## Findings of the standard per 1,000 code lines, by family",
        "",
        "| Family | Before | After |",
        "|---|---|---|",
    ]
    lines.extend(
        f"| {name} | {tenths(old[name], code_lines[0], PER_THOUSAND)} "
        f"| {tenths(new[name], code_lines[1], PER_THOUSAND)} |"
        for name in ordered
    )
    return lines


def family(rule: str) -> str:
    """Give the family of a rule identifier.

    Args:
        rule: An identifier such as `PYT-PERF-006`.

    Returns:
        Its family, such as `PYT-PERF`.
    """
    return rule.rpartition("-")[0]
