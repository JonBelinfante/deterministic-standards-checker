# python-kind: library
"""The verdict: the results of one run, rendered as text or JSON.

See design section 6. The module holds no rule logic and does not know
how a finding was found. The header takes the checker version and the
inputs as arguments. The shape is the shared one of the Bash and Compose
checkers (PRD section 11, AC9 to AC11).
"""

from __future__ import annotations

__all__ = ["CHECKER", "Verdict", "build", "render_json", "render_text"]

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import chain
import json

from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.orchestrator import FileResult, Report

CHECKER = "dockerfilecheck"
CONFORMS = "conforms"
DOES_NOT_CONFORM = "does-not-conform"
RESULT = "result"
NEWLINE = "\n"
JSON_INDENT = 2


@dataclass(frozen=True)
class Verdict:
    """The results of one run.

    Attributes:
        header: The checker, the standard and the inputs.
        files: The result for each file.
    """

    header: dict[str, object]
    files: list[FileResult]

    @property
    def conforms(self) -> bool:
        """Say whether every file conforms.

        Returns:
            Whether every file conforms.
        """
        return all(result.conforms for result in self.files)


def build(
    catalogue: Catalogue,
    results: Sequence[FileResult],
    *,
    rules_checked: int,
    checker_version: str,
    inputs: Sequence[str],
) -> Verdict:
    """Make the verdict of a run.

    Args:
        catalogue: The catalogue.
        results: The result for each file.
        rules_checked: The number of rules that were run.
        checker_version: The version of the checker.
        inputs: The paths of the files that were checked.

    Returns:
        The verdict.
    """
    header = {
        "checker": CHECKER,
        "checkerVersion": checker_version,
        "constitutionVersion": catalogue.constitution_version,
        "standard": catalogue.standard_name,
        "standardVersion": catalogue.standard_version,
        "rulesInStandard": len(catalogue.rules),
        "rulesChecked": rules_checked,
        "inputs": list(inputs),
    }
    return Verdict(header, list(results))


def wording(result: FileResult, header: dict[str, object]) -> str:
    """Say in words whether a file conforms.

    Args:
        result: The result for the file.
        header: The header of the verdict.

    Returns:
        The line for the file.
    """
    verb = "conforms to" if result.conforms else "does not conform to"
    return (
        f"{result.path}: {verb} the {header['standard']}, "
        f"version {header['standardVersion']}"
    )


def finding_lines(path: str, report: Report) -> list[str]:
    """Write the four lines of one finding.

    Args:
        path: The path of the file.
        report: The finding.

    Returns:
        The lines.
    """
    principles = ", ".join(report.principles)
    return [
        f"{path}:{report.line}:{report.column}  {report.rule}  "
        f"({principles})",
        f"  Found: {report.detail}",
        f"  Why: {report.reason}",
        f"  Fix: {report.fix}",
    ]


def result_lines(result: FileResult) -> list[str]:
    """Write the lines of the findings of one file.

    Args:
        result: The result for the file.

    Returns:
        The lines.
    """
    return list(
        chain.from_iterable(
            finding_lines(result.path, report) for report in result.reports
        )
    )


def render_text(verdict: Verdict) -> str:
    """Write the verdict as text.

    Args:
        verdict: The verdict.

    Returns:
        The text.
    """
    header = verdict.header
    lines = list(
        chain.from_iterable(result_lines(item) for item in verdict.files)
    )
    lines += [wording(item, header) for item in verdict.files]
    lines.append(
        f"{header['checker']} {header['checkerVersion']}; "
        f"constitution {header['constitutionVersion']}; "
        f"{header['rulesChecked']} of {header['rulesInStandard']} "
        "rules checked"
    )
    return NEWLINE.join(lines) + NEWLINE


def finding_data(report: Report) -> dict[str, object]:
    """Describe one finding for the JSON form.

    Args:
        report: The finding.

    Returns:
        The finding as data.
    """
    return {
        "rule": report.rule,
        "principles": list(report.principles),
        "location": {"line": report.line, "column": report.column},
        "detail": report.detail,
        "reason": report.reason,
        "fix": report.fix,
        RESULT: "fail",
    }


def file_data(result: FileResult) -> dict[str, object]:
    """Describe one file for the JSON form.

    Args:
        result: The result for the file.

    Returns:
        The file as data.
    """
    return {
        "path": result.path,
        "target": result.target,
        RESULT: CONFORMS if result.conforms else DOES_NOT_CONFORM,
        "rulesApplied": result.applied,
        "rulesNotApplicable": result.not_applicable,
        "findings": [finding_data(report) for report in result.reports],
    }


def render_json(verdict: Verdict) -> str:
    """Write the verdict as JSON.

    Args:
        verdict: The verdict.

    Returns:
        The JSON text.
    """
    data = {
        "header": verdict.header,
        "files": [file_data(result) for result in verdict.files],
        RESULT: CONFORMS if verdict.conforms else DOES_NOT_CONFORM,
    }
    text = json.dumps(data, indent=JSON_INDENT, ensure_ascii=False)
    return text + NEWLINE
