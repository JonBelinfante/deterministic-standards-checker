# python-kind: library
"""The verdict: what the checker says, for a machine and a person.

The shape is the shared contract of PRD section 11: every finding
carries its rule, principles, location, reason, how to fix it and its
result. The wording of the overall result is "conforms to standard X,
version Y", never "this script is good" (AC11). Pass or fail only (F4).
"""
from __future__ import annotations

__all__ = ["FileVerdict", "Finding", "Identity", "RuleRecord", "Verdict"]

from dataclasses import dataclass, field
import json

PASS, FAIL = "pass", "fail"
_RESULT = "result"
_NEWLINE = "\n"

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
    """One finding of a rule.

    Attributes:
        rule: The ID of the rule.
        principles: The principles, as {"id": "P3", "name": "..."}.
        line: The line.
        column: The column.
        detail: What was found.
        reason: Why the rule exists.
        fix: How to fix it.
        result: The result, which is fail.
    """

    rule: str
    principles: list[dict[str, str]]  # [{"id": "P3", "name": "..."}]
    line: int
    column: int
    detail: str
    reason: str
    fix: str
    result: str = FAIL

    def to_dict(self) -> dict[str, object]:
        """Give the finding in its JSON shape.

        Returns:
            The finding.
        """
        return {
            "rule": self.rule,
            "principle": self.principles,
            "location": {"line": self.line, "column": self.column},
            "detail": self.detail,
            "reason": self.reason,
            "fix": self.fix,
            _RESULT: self.result,
        }


@dataclass
class FileVerdict:
    """The verdict on one file.

    Attributes:
        path: The path of the file.
        tier: The tier of the script, or None.
        result: pass or fail.
        findings: The findings.
        rules_applied: The rules that applied.
        rules_not_applicable: The rules that did not.
        sha256: The digest of the file, for the trail only.
        size: The size of the file in bytes, for the trail only.
        parsed: Whether the file parsed, for the trail only.
        rule_records: What each rule did, for the trail only.
    """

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

    def to_dict(self) -> dict[str, object]:
        """Give the verdict on the file in its JSON shape.

        Returns:
            The verdict. The fields for the trail are not in it.
        """
        out: dict[str, object] = {"path": self.path}
        if self.tier:
            out["tier"] = self.tier
        out[_RESULT] = self.result
        out["findings"] = [finding.to_dict() for finding in self.findings]
        out["rulesApplied"] = self.rules_applied
        out["rulesNotApplicable"] = self.rules_not_applicable
        return out


@dataclass(frozen=True)
class Identity:
    """What judged the files: the checker, the standard and the parser.

    Attributes:
        checker: The name of the checker.
        checker_version: Its version.
        standard_name: The name of the standard.
        standard_version: The version of the standard.
        constitution_version: The version of the constitution.
        parser_name: The name of the parser.
        parser_version: Its version.
    """

    checker: str
    checker_version: str
    standard_name: str
    standard_version: int
    constitution_version: int
    parser_name: str
    parser_version: str

    @property
    def standard_phrase(self) -> str:
        """The standard and its version, in words.

        Returns:
            The words.
        """
        return f"the {self.standard_name}, version {self.standard_version}"


@dataclass
class Verdict:
    """The verdict on a run.

    Attributes:
        identity: What judged the files.
        config: The thresholds.
        rules_in_standard: The number of rules in the standard.
        rules_checked: The number of rules that were checked.
        files: The verdicts on the files.
        result: pass or fail.
        summary: The overall result in words.
        catalogue_sha256: The digest of the rule data, for the trail
            only.
    """

    identity: Identity
    config: dict[str, int]
    rules_in_standard: int
    rules_checked: int
    files: list[FileVerdict] = field(default_factory=list)
    result: str = PASS
    summary: str = ""
    catalogue_sha256: str = ""  # for the optional trail only

    @property
    def inputs(self) -> list[str]:
        """The paths of the files that were judged.

        Returns:
            The paths.
        """
        return [judged.path for judged in self.files]

    def finalise(self) -> None:
        """Set the file results, the overall result and the summary."""
        failed = 0
        for judged in self.files:
            judged.result = FAIL if judged.findings else PASS
            failed += bool(judged.findings)
        self.result = FAIL if failed else PASS
        self.summary = (
            _summary(len(self.files), failed, self.identity.standard_phrase)
            + self._coverage_note()
        )

    def _coverage_note(self) -> str:
        """Say that not every rule was checked, if that is so.

        Returns:
            The note, or an empty string.
        """
        if (
            self.rules_in_standard == 0
            or self.rules_checked >= self.rules_in_standard
        ):
            return ""
        return (
            f" Rules checked: {self.rules_checked} of "
            f"{self.rules_in_standard}."
        )

    def to_dict(self) -> dict[str, object]:
        """Give the verdict in its JSON shape.

        Returns:
            The verdict.
        """
        return {
            "checker": self.identity.checker,
            "checkerVersion": self.identity.checker_version,
            "standard": {
                "name": self.identity.standard_name,
                "version": self.identity.standard_version,
            },
            "constitutionVersion": self.identity.constitution_version,
            "parser": {
                "name": self.identity.parser_name,
                "version": self.identity.parser_version,
            },
            "config": self.config,
            "rulesInStandard": self.rules_in_standard,
            "rulesChecked": self.rules_checked,
            "inputs": self.inputs,
            _RESULT: self.result,
            "summary": self.summary,
            "files": [judged.to_dict() for judged in self.files],
        }

    # -- the two forms
    def render_json(self) -> str:
        """Render the verdict as JSON.

        Returns:
            The text, ending in a newline.
        """
        return (
            json.dumps(self.to_dict(), indent=2, ensure_ascii=False) + _NEWLINE
        )

    def render_text(self) -> str:
        """Render the verdict as text.

        Returns:
            The text.
        """
        out = [self._header_line()]
        for judged in self.files:
            out.extend(
                _finding_text(judged.path, fd) for fd in judged.findings
            )
        out.append(_NEWLINE)
        out.extend(self._outcome_line(judged) for judged in self.files)
        note = self._coverage_note().strip()
        if note:
            out.append(note + _NEWLINE)
        return "".join(out)

    def _header_line(self) -> str:
        who = self.identity
        return (
            f"{who.checker} {who.checker_version} | "
            f"{who.standard_name} version {who.standard_version}"
            f" | constitution version {who.constitution_version}"
            f" | rules checked {self.rules_checked} of "
            f"{self.rules_in_standard}\n"
        )

    def _outcome_line(self, judged: FileVerdict) -> str:
        if judged.result == PASS:
            return (
                f"{judged.path} conforms to {self.identity.standard_phrase}.\n"
            )
        count = len(judged.findings)
        return (
            f"{judged.path} does not conform to "
            f"{self.identity.standard_phrase} ({count} "
            f"finding{'' if count == 1 else 's'}).\n"
        )


def _finding_text(path: str, finding: Finding) -> str:
    principles = ", ".join(
        f"{principle['id']} {principle['name']}"
        for principle in finding.principles
    )
    return (
        f"\n{path}:{finding.line}:{finding.column}  "
        f"{finding.rule}  ({principles})\n"
        f"  Found: {finding.detail}\n  Why: {finding.reason}\n  "
        f"Fix: {finding.fix}\n"
    )


def _summary(total: int, failed: int, standard: str) -> str:
    """Say the overall result in words.

    Args:
        total: The number of files.
        failed: The number that do not conform.
        standard: The words that name the standard.

    Returns:
        The sentence.
    """
    if total == 1:
        return (
            f"1 file {'does not conform' if failed else 'conforms'} to "
            f"{standard}."
        )
    if failed == 0:
        return f"{total} files conform to {standard}."
    if failed == 1:
        return f"1 of {total} files does not conform to {standard}."
    return f"{failed} of {total} files do not conform to {standard}."
