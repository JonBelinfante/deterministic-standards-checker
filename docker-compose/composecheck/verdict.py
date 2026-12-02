# python-kind: library
"""The verdict: the results of one run, as text or JSON.

See design section 6. It holds no rule logic and does not know how a
finding was found. The header takes the checker version and the inputs
as arguments; the schema SHA-256 joins it when the schema validator is
built (phase 3).
"""

from __future__ import annotations

__all__ = ["CHECKER", "Verdict", "build", "render_json", "render_text"]

from collections.abc import Sequence
from dataclasses import dataclass
import json

from composecheck.catalogue import Catalogue
from composecheck.orchestrator import FileResult, Report

CHECKER = "composecheck"
CONFORMS = "conforms"
DOES_NOT_CONFORM = "does-not-conform"
RESULT = "result"
NEWLINE = "\n"


@dataclass(frozen=True)
class Verdict:
    """The result of one run.

    Attributes:
        header: What was run, against which standard.
        files: The result of each file.
    """

    header: dict[str, object]
    files: list[FileResult]

    @property
    def conforms(self) -> bool:
        """Say whether every file conforms.

        Returns:
            True when each file conforms.
        """
        return all(result.conforms for result in self.files)


def build(
    catalogue: Catalogue,
    results: Sequence[FileResult],
    *,
    rules_checked: int,
    checker_version: str,
    inputs: Sequence[str],
    env_files: Sequence[str],
    extra_header: dict[str, object] | None = None,
) -> Verdict:
    """Put the header on the results of a run.

    Args:
        catalogue: The catalogue.
        results: The result of each file.
        rules_checked: The number of rules that ran.
        checker_version: The version of the checker.
        inputs: The files that were checked.
        env_files: The env files that were used.
        extra_header: Further entries of the header.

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
        "envFiles": list(env_files),
    }
    header.update(extra_header or {})
    return Verdict(header, list(results))


def _wording(result: FileResult, header: dict[str, object]) -> str:
    # The sentence that says whether one file conforms.
    verb = "conforms to" if result.conforms else "does not conform to"
    return (
        f"{result.path}: {verb} the {header['standard']}, version "
        f"{header['standardVersion']}"
    )


def _finding_lines(path: str, report: Report) -> list[str]:
    # The lines that describe one finding.
    principles = ", ".join(report.principles)
    return [
        f"{path}:{report.line}:{report.column}  {report.rule}  "
        f"({principles})",
        f"  Found: {report.detail}",
        f"  Why: {report.reason}",
        f"  Fix: {report.fix}",
    ]


def render_text(verdict: Verdict) -> str:
    """Render a verdict as text.

    Args:
        verdict: The verdict.

    Returns:
        The text, ending in a line feed.
    """
    header = verdict.header
    lines = []
    for result in verdict.files:
        for report in result.reports:
            lines.extend(_finding_lines(result.path, report))
    lines.extend(_wording(result, header) for result in verdict.files)
    lines.append(
        f"{header['checker']} {header['checkerVersion']}; constitution "
        f"{header['constitutionVersion']}; "
        f"{header['rulesChecked']} of {header['rulesInStandard']} rules "
        "checked"
    )
    return NEWLINE.join(lines) + NEWLINE


def _verdict_word(*, conforms: bool) -> str:
    # The word of a result in JSON.
    return CONFORMS if conforms else DOES_NOT_CONFORM


def _finding_data(report: Report) -> dict[str, object]:
    # One finding as JSON data.
    return {
        "rule": report.rule,
        "principles": list(report.principles),
        "location": {"line": report.line, "column": report.column},
        "detail": report.detail,
        "reason": report.reason,
        "fix": report.fix,
        RESULT: "fail",
    }


def _file_data(result: FileResult) -> dict[str, object]:
    # The result of one file as JSON data.
    return {
        "path": result.path,
        "kind": result.kind,
        RESULT: _verdict_word(conforms=result.conforms),
        "rulesApplied": result.applied,
        "rulesNotApplicable": result.not_applicable,
        "findings": [_finding_data(report) for report in result.reports],
    }


def render_json(verdict: Verdict) -> str:
    """Render a verdict as JSON.

    Args:
        verdict: The verdict.

    Returns:
        The JSON, ending in a line feed.
    """
    data = {
        "header": verdict.header,
        "files": [_file_data(result) for result in verdict.files],
        RESULT: _verdict_word(conforms=verdict.conforms),
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + NEWLINE
