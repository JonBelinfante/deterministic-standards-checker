# python-kind: library
"""The verdict: what the checker says, for a machine and a person.

The shape is the shared contract of PRD section 11: every finding
carries its rule, principles, location, reason, how to fix it and its
result. The wording of the overall result is "conforms to standard X,
version Y", never "this script is good" (AC11). Pass or fail only (F4).
"""
from __future__ import annotations

__all__ = [
    "FileFacts",
    "FileVerdict",
    "Finding",
    "Identity",
    "RuleFailure",
    "RuleRecord",
    "Verdict",
]

from dataclasses import dataclass, field
import json

PASS, FAIL = "pass", "fail"
# Only when a rule failed inside the checker (decision 028). It is never
# a verdict on the code, and the exit code is 3.
INCOMPLETE = "incomplete"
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


@dataclass(frozen=True)
class RuleFailure:
    """A rule that failed inside the checker, on one file.

    It is a defect in the checker, not a finding about the code, so
    it is kept apart from the findings (decision 028).

    Attributes:
        rule: The ID of the rule.
        error: The kind of error and its message.
        where: The module and line where the error was raised.
    """

    rule: str
    error: str
    where: str

    def to_dict(self) -> dict[str, str]:
        """Give the failure in its JSON shape.

        Returns:
            The failure.
        """
        return {"rule": self.rule, "error": self.error, "where": self.where}

    def sentence(self) -> str:
        """Say what failed.

        Returns:
            The sentence, without a full stop.
        """
        return f"rule {self.rule} failed ({self.error}, at {self.where})"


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


@dataclass(frozen=True)
class FileFacts:
    """What the trail records of a file, besides its verdict.

    Attributes:
        sha256: The digest of the file.
        size: The size of the file in bytes.
        parsed: Whether the file parsed.
    """

    sha256: str = ""
    size: int = 0
    parsed: bool = True


@dataclass
class FileVerdict:
    """The verdict on one file.

    Attributes:
        path: The path of the file.
        tier: The tier of the script, or None.
        result: pass or fail.
        findings: The findings.
        rule_failures: The rules that failed inside the checker.
        rules_applied: The rules that applied.
        rules_not_applicable: The rules that did not.
        facts: What the trail records of the file, for the trail only.
        rule_records: What each rule did, for the trail only.
    """

    path: str
    tier: str | None = None
    result: str = PASS
    findings: list[Finding] = field(default_factory=list)
    rule_failures: list[RuleFailure] = field(default_factory=list)
    rules_applied: list[str] = field(default_factory=list)
    rules_not_applicable: list[str] = field(default_factory=list)
    # For the optional trail only. They are not in the text or JSON form
    # of the verdict.
    facts: FileFacts = field(default_factory=lambda: FileFacts())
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
        if self.rule_failures:
            out["ruleFailures"] = [
                failure.to_dict() for failure in self.rule_failures
            ]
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
        result: pass or fail, or incomplete if a rule failed.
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

    @property
    def incomplete(self) -> bool:
        """Say whether a rule failed inside the checker.

        Returns:
            True if the run has no verdict (decision 028).
        """
        return self.result == INCOMPLETE

    def finalise(self) -> None:
        """Set the file results, the overall result and the summary."""
        failed = 0
        broken = 0
        for judged in self.files:
            judged.result = FAIL if judged.findings else PASS
            failed += bool(judged.findings)
            broken += bool(judged.rule_failures)
        self.result = FAIL if failed else PASS
        self.summary = (
            _summary(len(self.files), failed, self.identity.standard_phrase)
            + self._coverage_note()
        )
        if broken:
            self.result = INCOMPLETE
            self.summary = _incomplete_summary(broken, failed)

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
            for principle, group in _by_principle(judged.findings):
                out.append(_group_heading(judged.path, principle, group))
                out.extend(_finding_text(judged.path, fd) for fd in group)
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
        if judged.rule_failures:
            return _incomplete_text(judged)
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


def _incomplete_text(judged: FileVerdict) -> str:
    """Say that a file has no verdict because a rule failed.

    Args:
        judged: The verdict on the file.

    Returns:
        The lines, ending in a newline.
    """
    count = len(judged.findings)
    plural = "" if count == 1 else "s"
    made = f"{count} finding{plural} made by the other rules"
    lines = [
        f"{judged.path}: NO VERDICT. The checker failed inside "
        f"{len(judged.rule_failures)} "
        f"rule{'' if len(judged.rule_failures) == 1 else 's'} "
        f"and the list of findings may be incomplete ({made}).\n"
    ]
    lines += [f"  {failure.sentence()}\n" for failure in judged.rule_failures]
    return "".join(lines)


def _incomplete_summary(broken: int, failed: int) -> str:
    """Say in words that the run has no verdict.

    Args:
        broken: The number of files in which a rule failed.
        failed: The number of files with findings.

    Returns:
        The sentence.
    """
    return (
        f"No verdict: the checker failed inside a rule on {broken} "
        f"file{'' if broken == 1 else 's'}, so the findings may be "
        f"incomplete ({failed} file{'' if failed == 1 else 's'} with "
        "findings). This is a defect in the checker, not in the code."
    )


def _by_principle(
    findings: list[Finding],
) -> list[tuple[dict[str, str], list[Finding]]]:
    """Group the findings of a file by their first principle, P1 first.

    The order inside a group is the order the findings already have.

    Args:
        findings: The findings of one file, in report order.

    Returns:
        Each principle that has findings, with those findings.
    """
    groups: dict[int, tuple[dict[str, str], list[Finding]]] = {}
    for finding in findings:
        first = finding.principles[0]
        number = int(first["id"][1:])  # so that P2 sorts before P10
        groups.setdefault(number, (first, []))[1].append(finding)
    return [groups[number] for number in sorted(groups)]


def _group_heading(
    path: str, principle: dict[str, str], group: list[Finding]
) -> str:
    """Write the heading above one principle's findings in a file.

    Args:
        path: The file.
        principle: The principle, as {"id": "P3", "name": "..."}.
        group: The findings under it.

    Returns:
        The heading, with its blank line before.
    """
    count = len(group)
    return (
        f"\n== {path}: {principle['id']} {principle['name']} "
        f"({count} finding{'' if count == 1 else 's'}) ==\n"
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
