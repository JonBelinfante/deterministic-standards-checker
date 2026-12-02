# python-kind: library
"""The verdict: the results of one run, rendered as text or JSON (design section 6).

Holds no rule logic and does not know how a finding was found. The header takes the checker version and the inputs as
arguments; the schema SHA-256 joins it when the schema validator is built (phase 3).
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Sequence

from composecheck.catalogue import Catalogue
from composecheck.orchestrator import FileResult

CHECKER = "composecheck"


@dataclass(frozen=True)
class Verdict:
    header: dict
    files: list[FileResult]

    @property
    def conforms(self) -> bool:
        return all(result.conforms for result in self.files)


def build(
    catalogue: Catalogue,
    results: Sequence[FileResult],
    *,
    rules_checked: int,
    checker_version: str,
          inputs: Sequence[str],
          env_files: Sequence[str],
          extra_header: dict | None = None
      ) -> Verdict:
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


def _wording(result: FileResult, header: dict) -> str:
    verb = "conforms to" if result.conforms else "does not conform to"
    return (
        f"{result.path}: {verb} the {header['standard']}, version "
        f"{header['standardVersion']}"
    )


def render_text(verdict: Verdict) -> str:
    header = verdict.header
    lines = []
    for result in verdict.files:
        for report in result.reports:
            principles = ", ".join(report.principles)
            lines.append(
                f"{result.path}:{report.line}:{report.column}  {report.rule}  "
                f"({principles})"
            )
            lines.append(f"  Found: {report.detail}")
            lines.append(f"  Why: {report.reason}")
            lines.append(f"  Fix: {report.fix}")
    for result in verdict.files:
        lines.append(_wording(result, header))
    lines.append(
        f"{header['checker']} {header['checkerVersion']}; constitution "
        f"{header['constitutionVersion']}; "
        f"{header['rulesChecked']} of {header['rulesInStandard']} rules "
        "checked"
    )
    return "\n".join(lines) + "\n"


def render_json(verdict: Verdict) -> str:
    files = []
    for result in verdict.files:
        files.append({
            "path": result.path,
            "kind": result.kind,
            "result": "conforms" if result.conforms else "does-not-conform",
            "rulesApplied": result.applied,
            "rulesNotApplicable": result.not_applicable,
            "findings": [
                {
                    "rule": report.rule,
                    "principles": list(report.principles),
                    "location": {"line": report.line, "column": report.column},
                    "detail": report.detail,
                    "reason": report.reason,
                    "fix": report.fix,
                    "result": "fail",
                }
                for report in result.reports
            ],
        })
    data = {
        "header": verdict.header,
        "files": files,
        "result": "conforms" if verdict.conforms else "does-not-conform",
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"
