# python-kind: library
"""The verdict: what the checker says, in a form a machine can read and a
person can read.

The shape is the shared contract of PRD section 11: every finding
carries its rule, principles, location, reason, how to fix it and its
result. The wording of the overall result is "conforms to standard X,
version Y", never "this script is good" (AC11). Pass or fail only (F4).
"""
from __future__ import annotations

__all__ = ["FileVerdict", "Finding", "RuleRecord", "Verdict"]

from dataclasses import dataclass, field
import json
from typing import Any

PASS, FAIL = "pass", "fail"

# What a rule did on a file (recorded for the optional trail, decision
# 017).
CLEAN, FINDINGS, NOT_APPLICABLE = "clean", "findings", "not-applicable"
# Why a rule did not apply.
OUTSIDE_TIER, NO_TREE, NOTHING_TO_CHECK = (
    "outside-tier",
    "no-tree",
    "nothing-to-check",
)


@dataclass
class RuleRecord:
    """One rule's execution on one file."""

    rule: str
    stage: int
    outcome: str  # CLEAN, FINDINGS or NOT_APPLICABLE
    reason: str | None = None  # only for NOT_APPLICABLE
    at: list[tuple[int, int]] = field(
        default_factory=list
    )  # (line, column) of each finding, in order


@dataclass
class Finding:
    rule: str
    principles: list[dict[str, str]]  # [{"id": "P3", "name": "..."}]
    line: int
    column: int
    detail: str
    reason: str
    fix: str
    result: str = FAIL

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule": self.rule,
            "principle": self.principles,
            "location": {"line": self.line, "column": self.column},
            "detail": self.detail,
            "reason": self.reason,
            "fix": self.fix,
            "result": self.result,
        }


@dataclass
class FileVerdict:
    path: str
    tier: str | None = None
    result: str = PASS
    findings: list[Finding] = field(default_factory=list)
    rules_applied: list[str] = field(default_factory=list)
    rules_not_applicable: list[str] = field(default_factory=list)
    # For the optional trail only. They are not in the text or JSON form
    # of the verdict.
    sha256: str = ""
    size: int = 0
    parsed: bool = True
    rule_records: list[RuleRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"path": self.path}
        if self.tier:
            out["tier"] = self.tier
        out["result"] = self.result
        out["findings"] = [finding.to_dict() for finding in self.findings]
        out["rulesApplied"] = self.rules_applied
        out["rulesNotApplicable"] = self.rules_not_applicable
        return out


@dataclass
class Verdict:
    checker: str
    checker_version: str
    standard_name: str
    standard_version: int
    constitution_version: int
    parser_name: str
    parser_version: str
    config: dict[str, int]
    rules_in_standard: int
    rules_checked: int
    files: list[FileVerdict] = field(default_factory=list)
    result: str = PASS
    summary: str = ""
    catalogue_sha256: str = ""  # for the optional trail only

    @property
    def inputs(self) -> list[str]:
        return [judged.path for judged in self.files]

    def finalise(self) -> None:
        """Set each file's result, the overall result and the summary."""
        failed = 0
        for judged in self.files:
            judged.result = FAIL if judged.findings else PASS
            failed += bool(judged.findings)
        self.result = FAIL if failed else PASS
        self.summary = (
            _summary(len(self.files), failed, self._standard_phrase())
            + self._coverage_note()
        )

    def _standard_phrase(self) -> str:
        return f"the {self.standard_name}, version {self.standard_version}"

    def _coverage_note(self) -> str:
        if (
            self.rules_in_standard == 0
            or self.rules_checked >= self.rules_in_standard
        ):
            return ""
        return f" Rules checked: {self.rules_checked} of {self.rules_in_standard}."

    def to_dict(self) -> dict[str, Any]:
        return {
            "checker": self.checker,
            "checkerVersion": self.checker_version,
            "standard": {
                "name": self.standard_name,
                "version": self.standard_version,
            },
            "constitutionVersion": self.constitution_version,
            "parser": {
                "name": self.parser_name,
                "version": self.parser_version,
            },
            "config": self.config,
            "rulesInStandard": self.rules_in_standard,
            "rulesChecked": self.rules_checked,
            "inputs": self.inputs,
            "result": self.result,
            "summary": self.summary,
            "files": [judged.to_dict() for judged in self.files],
        }

    # -- the two forms
    # -------------------------------------------------------------------
    def render_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False) + "\n"

    def render_text(self) -> str:
        out = [
            f"{self.checker} {self.checker_version} | {self.standard_name} version {self.standard_version}"
            f" | constitution version {self.constitution_version}"
            f" | rules checked {self.rules_checked} of {self.rules_in_standard}\n"
        ]
        for judged in self.files:
            for fd in judged.findings:
                principles = ", ".join(
                    f"{principle['id']} {principle['name']}"
                    for principle in fd.principles
                )
                out.append(
                    f"\n{judged.path}:{fd.line}:{fd.column}  {fd.rule}  ({principles})\n"
                )
                out.append(
                    f"  Found: {fd.detail}\n  Why: {fd.reason}\n  Fix: {fd.fix}\n"
                )
        out.append("\n")
        for judged in self.files:
            if judged.result == PASS:
                out.append(
                    f"{judged.path} conforms to {self._standard_phrase()}.\n"
                )
            else:
                count = len(judged.findings)
                out.append(
                    f"{judged.path} does not conform to {self._standard_phrase()} ({count} finding{'' if count == 1 else 's'}).\n"
                )
        note = self._coverage_note().strip()
        if note:
            out.append(note + "\n")
        return "".join(out)


def _summary(total: int, failed: int, standard: str) -> str:
    if total == 1:
        return f"1 file {'does not conform' if failed else 'conforms'} to {standard}."
    if failed == 0:
        return f"{total} files conform to {standard}."
    if failed == 1:
        return f"1 of {total} files does not conform to {standard}."
    return f"{failed} of {total} files do not conform to {standard}."
