# python-kind: library
"""Count the findings of the Python standard in the measured files.

The checker is run in memory on each file. A file that does not declare
its profile is judged as the profile `files.profile_of` infers, with the
declaration added in memory, so a file written before the standard is
judged by the same rules as one written to it. The line numbers given
are those of the file on disk.
"""

__all__ = ["CATEGORIES", "Finding", "find"]

from collections.abc import Sequence
from dataclasses import dataclass

from pythoncheck import catalogue, deadline
from pythoncheck.orchestrator import Orchestrator
from pythoncheck.rules import registry
from pythoncheck.sources import Source
from pythoncheck.syntax import parse
from survey.files import Module

CATEGORIES = {
    "unused": (
        "PYT-ERR-011",
        "PYT-FLOW-010",
        "PYT-SCOPE-001",
        "PYT-SCOPE-002",
        "PYT-SCOPE-008",
    ),
    "performance": (
        "PYT-PERF-001",
        "PYT-PERF-002",
        "PYT-PERF-003",
        "PYT-PERF-004",
        "PYT-PERF-005",
        "PYT-PERF-006",
        "PYT-RE-003",
    ),
    "idiom": (
        *(f"PYT-IDIOM-{number:03d}" for number in range(1, 18)),
        "PYT-CLS-004",
        "PYT-DATA-002",
        "PYT-FLOW-003",
        "PYT-FLOW-004",
        "PYT-TYPE-005",
        "PYT-TYPE-009",
    ),
}


@dataclass(frozen=True)
class Finding:
    """One finding of the standard.

    Attributes:
        rule: The rule identifier, such as `PYT-PERF-006`.
        path: The path of the file.
        line: The line on disk, counted from 1.
    """

    rule: str
    path: str
    line: int


def declared_bytes(module: Module) -> tuple[bytes, int]:
    """Give the bytes to judge, with a declaration added when missing.

    Args:
        module: The file.

    Returns:
        The bytes, and the line after which a declaration was added, or
        -1 when none was.
    """
    if module.declared:
        return module.data, -1
    line = f"# python-kind: {module.profile}\n".encode()
    if module.data.startswith(b"#!"):
        head, _, rest = module.data.partition(b"\n")
        return head + b"\n" + line + rest, 1
    return line + module.data, 0


def judge(module: Module, checker: Orchestrator) -> list[Finding]:
    """Run the checker on one file.

    Args:
        module: The file.
        checker: The orchestrator with every rule.

    Returns:
        Its findings, with the lines of the file on disk.
    """
    data, added = declared_bytes(module)
    result = checker.check_file(Source(module.path, data, parse.parse(data)))
    return [
        Finding(
            report.rule,
            module.path,
            report.line - 1 if 0 <= added < report.line else report.line,
        )
        for report in result.reports
    ]


def find(modules: Sequence[Module]) -> list[Finding]:
    """Run every rule of the standard on the measured files.

    Args:
        modules: The files of the survey.

    Returns:
        Every finding, in file order and then in the checker's order.
    """
    checker = Orchestrator(
        catalogue.Catalogue.load(), registry.all_rules(), deadline.factory()
    )
    found = []
    for module in modules:
        if module.measured:
            found.extend(judge(module, checker))
    return found
