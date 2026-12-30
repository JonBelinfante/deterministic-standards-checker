# python-kind: library
"""The trail: a record of every rule execution on every file.

This is Java decision 016, PRD F11 and AC22, and the same format as
Bash decision 017. It is one more rendering of the same `Verdict`, like
the text and JSON forms, so it cannot disagree with them. It holds no
time, host, user, environment value or absolute path, so the same
inputs give the same trail byte for byte.

One JSON object per line, in a fixed order: a `run` record; then for
each file, in path order, a `file` record and a `rule` record for each
rule in ID order; then a `result` record.
"""

__all__ = ["Lineage", "RECORD_KEYS", "render"]

from collections.abc import Mapping
import hashlib
import json
from typing import Any, NamedTuple

from javacheck import verdict

CLEAN = "clean"
FINDINGS = "findings"
NOT_APPLICABLE = "not-applicable"
NOTHING = verdict.NOTHING_TO_CHECK

_RECORD = "record"
_PATH = "path"
_FINDINGS = "findings"
_RESULT = "result"
_OUTCOME = "outcome"
_CATALOGUE = "catalogueSha256"
# What the run record takes from the header of the verdict, in order.
_FROM_HEADER = (
    "checker",
    "checkerVersion",
    "standardVersion",
    "constitutionVersion",
    "thresholds",
    "rulesInStandard",
    "rulesChecked",
)

RECORD_KEYS = {
    "run": [_RECORD, *_FROM_HEADER, _CATALOGUE],
    "file": [_RECORD, _PATH, "sha256", "bytes", "kind", "state"],
    _RESULT: [_RECORD, _RESULT, "files", _FINDINGS, "verdictSha256"],
}


class Lineage(NamedTuple):
    """What the trail records besides the verdict.

    Attributes:
        catalogue_sha256: The hash of `rules.json`.
        stages: The reporting stage of each rule, by full identifier.
        inputs: The bytes of each input file, by path.
    """

    catalogue_sha256: str
    stages: Mapping[str, int]
    inputs: Mapping[str, bytes]


def render(result: verdict.Verdict, lineage: Lineage) -> str:
    """Render the trail of a verdict.

    Args:
        result: The verdict.
        lineage: The catalogue hash, the stages and the input files.

    Returns:
        JSON Lines, ending with a newline.
    """
    lines: list[dict[str, Any]] = [_run_record(result, lineage)]
    for judged in result.files:
        lines.append(_file_record(judged, lineage.inputs[judged.path]))
        lines += _rule_records(judged, lineage.stages)
    lines.append(_result_record(result))
    return "".join(
        json.dumps(line, separators=(",", ":"), ensure_ascii=False) + "\n"
        for line in lines
    )


def _run_record(
    result: verdict.Verdict, lineage: Lineage
) -> dict[str, Any]:
    """Make the record that opens the trail.

    Args:
        result: The verdict.
        lineage: The catalogue hash, the stages and the input files.

    Returns:
        The record.
    """
    header = result.header
    return {
        _RECORD: "run",
        **{key: header[key] for key in _FROM_HEADER},
        _CATALOGUE: lineage.catalogue_sha256,
    }


def _file_record(judged: verdict.FileResult, data: bytes) -> dict[str, Any]:
    """Make the record of one file.

    Args:
        judged: The result for one file.
        data: The bytes of the file.

    Returns:
        The record.
    """
    return {
        _RECORD: "file",
        _PATH: judged.path,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "kind": judged.kind,
        "state": judged.state,
    }


def _result_record(result: verdict.Verdict) -> dict[str, Any]:
    """Make the record that closes the trail.

    Args:
        result: The verdict.

    Returns:
        The record.
    """
    return {
        _RECORD: _RESULT,
        _RESULT: "conforms" if result.conforms else "does-not-conform",
        "files": len(result.files),
        _FINDINGS: sum(len(judged.reports) for judged in result.files),
        "verdictSha256": hashlib.sha256(
            verdict.render_json(result).encode("utf-8")
        ).hexdigest(),
    }


def _rule_records(
    judged: verdict.FileResult, stages: Mapping[str, int]
) -> list[dict[str, Any]]:
    """Make the record of each rule on one file, in ID order.

    Args:
        judged: The result for one file.
        stages: The reporting stage of each rule.

    Returns:
        One record for each rule that was applied or not applicable.
    """
    reasons = dict(zip(judged.not_applicable, judged.reasons, strict=False))
    skipped = set(judged.not_applicable)
    return [
        _rule_record(
            judged.path,
            rule,
            stages[rule],
            None if rule not in skipped else reasons.get(rule, NOTHING),
            [
                [report.line, report.column]
                for report in judged.reports
                if report.rule == rule
            ],
        )
        for rule in sorted((*judged.applied, *judged.not_applicable))
    ]


def _rule_record(
    path: str, rule: str, stage: int, reason: str | None, at: list[list[int]]
) -> dict[str, Any]:
    """Make the record of one rule on one file.

    Args:
        path: The path of the file.
        rule: The rule.
        stage: The reporting stage of the rule.
        reason: Why the rule did not apply, or None when it applied.
        at: The line and column of each finding.

    Returns:
        The record.
    """
    out: dict[str, Any] = {
        _RECORD: "rule",
        _PATH: path,
        "rule": rule,
        "stage": stage,
    }
    if reason is not None:
        return {**out, _OUTCOME: NOT_APPLICABLE, "reason": reason}
    if not at:
        return {**out, _OUTCOME: CLEAN, _FINDINGS: 0}
    return {**out, _OUTCOME: FINDINGS, _FINDINGS: len(at), "at": at}
