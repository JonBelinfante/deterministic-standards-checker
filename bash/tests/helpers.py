# python-kind: test
"""Helpers for testing a rule on a script.

from tests.helpers import run_rule, where run_rule(Fmt005, "f() {\\n#
note\\n  echo a\\n}\\n").findings     # -> [Finding(2, 1, ...)]
where(Fmt005, "f() {\\n# note\\n  echo a\\n}\\n")               # ->
[(2, 1)]
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import unittest
from typing import NamedTuple, Optional, Type

from bashcheck.config import Thresholds
from bashcheck.rules.base import Outcome, Rule
from bashcheck.sources import SourceFile

ROOT = str(Path(__file__).absolute().parent.parent)
DATA = str(Path(ROOT, "tests", "data"))  # inputs used only by the Python tests
TESTDATA = str(Path(ROOT, "testdata"))  # golden cases and corpora


def in_ci() -> bool:
    """True when the tests run in continuous integration (GitHub Actions sets CI=true)."""
    return bool(os.environ.get("CI"))


def need(found, what: str) -> None:
    """Stop a test, or a whole class from its setUpClass, when a tool it
    needs is missing.

    On a developer's machine that is a skip, with the reason. In CI it
    is a failure: a check that CI cannot run is not a check, and a green
    pipeline must never mean that it was skipped. The fix for the
    failure is to install the tool in the workflow
    (.github/workflows/ci.yml), not to skip the test."""
    if found:
        return
    if in_ci():
        raise AssertionError(
            f"{what} is required in CI and was not found; install "
            "it in .github/workflows/ci.yml"
        )
    raise unittest.SkipTest(f"{what} is not installed on this machine")


def needs(found, what: str):
    """A class decorator form of `need`: the class is skipped (or, in CI, fails) when `found` is false."""

    def decorate(cls):
        if not found:

            def set_up_class(klass):
                need(False, what)

            cls.setUpClass = classmethod(set_up_class)
        return cls

    return decorate


def read_text(*parts: str) -> str:
    """The text of a file, read and closed."""
    with open(str(Path(*parts)), encoding="utf-8") as handle:
        return handle.read()


def read_bytes(*parts: str) -> bytes:
    """The bytes of a file, read and closed."""
    with open(str(Path(*parts)), "rb") as handle:
        return handle.read()


def source(text: str, path: str = "test.sh") -> SourceFile:
    return SourceFile(path, text.encode("utf-8"))


def run_rule(
    rule: Type[Rule], text: str, config: Optional[Thresholds] = None
) -> Outcome:
    """Run one rule class on a script given as text."""
    return rule().check(source(text), config or Thresholds())


def where(rule: Type[Rule], text: str) -> list[tuple[int, int]]:
    """(line, column) of each finding of one rule."""
    return [
        (finding.line, finding.column)
        for finding in run_rule(rule, text).findings
    ]


class Found(NamedTuple):
    rule: str  # short ID, FMT-001
    line: int
    col: int
    detail: str


def run_rules(rules: list[Type[Rule]], text: str) -> list[Found]:
    """Findings from several rule classes, in line order."""
    out = []
    for rule in rules:
        for finding in run_rule(rule, text).findings:
            out.append(Found(rule().short_id, finding.line, finding.column, finding.detail))
    return sorted(out, key=lambda finding: (finding.line, finding.col, finding.rule))


def read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


CANDIDATES = (
    "/opt/homebrew/bin/bash",
    "/usr/local/bin/bash",
    "/usr/bin/bash",
    "/bin/bash",
)


def is_bash_5_or_later(path):
    """The runtime library needs Bash 5.0 (the baseline of the standard); macOS ships 3.2, so `bash` alone may be too old."""
    probe = subprocess.run(
        [path, "-c", "echo $(( BASH_VERSINFO[0] * 100 + BASH_VERSINFO[1] ))"],
        capture_output=True,
        text=True,
        check=False,
    )
    return (
        probe.returncode == 0
        and probe.stdout.strip().isdigit()
        and int(probe.stdout) >= 500
    )


def find_bash():
    found = shutil.which("bash")
    for path in (found,) + CANDIDATES:
        if path and os.path.isfile(path) and is_bash_5_or_later(path):
            return path
    return None


BASH = find_bash()
