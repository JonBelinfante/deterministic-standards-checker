# python-kind: library
"""Helpers for testing a rule on a script.

from tests.helpers import run_rule, where run_rule(Fmt005, "f() {\\n#
note\\n  echo a\\n}\\n").findings     # -> [Finding(2, 1, ...)]
where(Fmt005, "f() {\\n# note\\n  echo a\\n}\\n")               # ->
[(2, 1)]
"""
from __future__ import annotations

__all__ = [
    "BASH",
    "CANDIDATES",
    "DATA",
    "Found",
    "ROOT",
    "TESTDATA",
    "find_bash",
    "in_ci",
    "is_bash_5_or_later",
    "lexical_absolute",
    "need",
    "needs",
    "read",
    "read_bytes",
    "read_text",
    "run_rule",
    "run_rules",
    "source",
    "where",
]

import functools
import os
from pathlib import Path
import shutil
import subprocess
from typing import Callable, NamedTuple
import unittest

from bashcheck.config import Thresholds
from bashcheck.rules.base import Outcome, Rule
from bashcheck.sources import SourceFile

ROOT = str(Path(__file__).absolute().parent.parent)
DATA = str(Path(ROOT, "tests", "data"))  # inputs used only by the Python tests
TESTDATA = str(Path(ROOT, "testdata"))  # golden cases and corpora

_UTF8 = "utf-8"

# BASH_VERSINFO as major * 100 + minor.
_BASH_5 = 500

_PROBE_SECONDS = 600


def lexical_absolute(name: str) -> str:
    """Make a path absolute and drop each `..` with the part before it.

    It works on the text alone: no link is followed.

    Args:
        name: A path.

    Returns:
        The absolute path.
    """
    path = Path(name).absolute()
    kept: list[str] = []
    for part in path.parts[1:]:
        if part != "..":
            kept.append(part)
        elif kept:
            kept.pop()
    return str(Path(path.anchor, *kept))


def in_ci() -> bool:
    """Say whether the tests run in continuous integration.

    True when the tests run in continuous integration (GitHub Actions
    sets CI=true).

    Returns:
        True or False.
    """
    return bool(os.environ.get("CI"))


def need(found: object, what: str) -> None:
    """Stop a test, or a class, when a tool it needs is missing.

    Stop a test, or a whole class from its setUpClass, when a tool it
    needs is missing.

    On a developer's machine that is a skip, with the reason. In CI it
    is a failure: a check that CI cannot run is not a check, and a green
    pipeline must never mean that it was skipped. The fix for the
    failure is to install the tool in the workflow
    (.github/workflows/ci.yml), not to skip the test.

    Args:
        found: Whether the tool was found.
        what: What is missing, for the reason.
    """
    if found:
        return
    if in_ci():
        raise AssertionError(
            f"{what} is required in CI and was not found; install "
            "it in .github/workflows/ci.yml"
        )
    raise unittest.SkipTest(f"{what} is not installed on this machine")


def _refuse(what: str, klass: type[unittest.TestCase]) -> None:
    """Refuse to set up a class that needs a missing tool.

    Args:
        what: What is missing.
        klass: The class being set up.
    """
    need(False, what)


def needs(
    found: object, what: str
) -> Callable[[type[unittest.TestCase]], type[unittest.TestCase]]:
    """Give the class decorator form of `need`.

    A class decorator form of `need`: the class is skipped (or, in CI,
    fails) when `found` is false.

    Args:
        found: Whether the tool was found.
        what: What is missing.

    Returns:
        The decorator.
    """

    def decorate(cls):
        if not found:
            cls.setUpClass = classmethod(functools.partial(_refuse, what))
        return cls

    return decorate


def read_text(*parts: str) -> str:
    """The text of a file, read and closed.

    Args:
        *parts: The parts of the path.

    Returns:
        The text.
    """
    with open(str(Path(*parts)), encoding=_UTF8) as handle:
        return handle.read()


def read_bytes(*parts: str) -> bytes:
    """The bytes of a file, read and closed.

    Args:
        *parts: The parts of the path.

    Returns:
        The bytes.
    """
    with open(str(Path(*parts)), "rb") as handle:
        return handle.read()


def source(text: str, path: str = "test.sh") -> SourceFile:
    """Make a source file from a script given as text.

    Args:
        text: The script.
        path: The name it is given.

    Returns:
        The source file.
    """
    return SourceFile(path, text.encode(_UTF8))


def run_rule(
    rule: type[Rule], text: str, config: Thresholds | None = None
) -> Outcome:
    """Run one rule class on a script given as text.

    Args:
        rule: The rule class.
        text: The script.
        config: The thresholds.

    Returns:
        The outcome of the rule.
    """
    return rule().check(source(text), config or Thresholds())


def where(rule: type[Rule], text: str) -> list[tuple[int, int]]:
    """Give the (line, column) of each finding of one rule.

    Args:
        rule: The rule class.
        text: The script.

    Returns:
        The positions.
    """
    return [
        (finding.line, finding.column)
        for finding in run_rule(rule, text).findings
    ]


class Found(NamedTuple):
    """One finding, with the short ID of its rule."""

    rule: str  # short ID, FMT-001
    line: int
    col: int
    detail: str


def run_rules(rules: list[type[Rule]], text: str) -> list[Found]:
    """Findings from several rule classes, in line order.

    Args:
        rules: The rule classes.
        text: The script.

    Returns:
        The findings.
    """
    out = []
    for rule in rules:
        out.extend(
            Found(
                rule().short_id, finding.line, finding.column, finding.detail
            )
            for finding in run_rule(rule, text).findings
        )
    return sorted(
        out, key=lambda finding: (finding.line, finding.col, finding.rule)
    )


def read(path: str) -> str:
    """Read a file as text.

    Args:
        path: The file.

    Returns:
        The text.
    """
    with open(path, encoding=_UTF8) as handle:
        return handle.read()


CANDIDATES = (
    "/opt/homebrew/bin/bash",
    "/usr/local/bin/bash",
    "/usr/bin/bash",
    "/bin/bash",
)


def is_bash_5_or_later(path: str) -> bool:
    """Say whether a Bash is version 5.0 or later.

    The runtime library needs Bash 5.0 (the baseline of the standard);
    macOS ships 3.2, so `bash` alone may be too old.

    Args:
        path: The Bash program.

    Returns:
        True or False.
    """
    probe = subprocess.run(
        [path, "-c", "echo $(( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] ))"],
        capture_output=True,
        text=True,
        check=False,
        timeout=_PROBE_SECONDS,
    )
    return (
        probe.returncode == 0
        and probe.stdout.strip().isdigit()
        and int(probe.stdout) >= _BASH_5
    )


def find_bash() -> str | None:
    """Find a Bash of version 5.0 or later.

    Returns:
        Its path, or None.
    """
    found = shutil.which("bash")
    for path in (found,) + CANDIDATES:
        if path and Path(path).is_file() and is_bash_5_or_later(path):
            return path
    return None


BASH = find_bash()
