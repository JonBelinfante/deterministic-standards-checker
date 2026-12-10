# python-kind: library
"""The trail: a record of every rule execution on every file.

This is decision 017, PRD F11 and AC22. It is one more rendering of the
same `Verdict`, like the text and JSON forms, so it cannot disagree with
them. It holds no time, host, user, environment value or absolute path,
so the same inputs give the same trail byte for byte.

One JSON object per line, in a fixed order: a `run` record; then for
each file a `file` record and a `rule` record for each rule in ID order;
then a `result` record.
"""
from __future__ import annotations

__all__ = ["RECORD_KEYS", "render"]

import hashlib
import json
from typing import Any

from bashcheck.verdict import (
    FINDINGS,
    FileVerdict,
    NOT_APPLICABLE,
    RuleRecord,
    Verdict,
)

_RECORD = "record"
_PATH = "path"
_FINDINGS = "findings"
_RESULT = "result"

RECORD_KEYS = {
    "run": [
        _RECORD,
        "checker",
        "checkerVersion",
        "standardVersion",
        "constitutionVersion",
        "parser",
        "catalogueSha256",
        "config",
        "rulesInStandard",
        "rulesChecked",
    ],
    "file": [_RECORD, _PATH, "sha256", "bytes", "tier", "parsed"],
    _RESULT: [_RECORD, _RESULT, "files", _FINDINGS, "verdictSha256"],
}


def render(verdict: Verdict) -> str:
    """Render the trail of a verdict.

    Args:
        verdict: The verdict.

    Returns:
        JSON Lines, ending with a newline.
    """
    lines: list[dict[str, Any]] = [_run_record(verdict)]
    for judged in verdict.files:
        lines.append(_file_record(judged))
        lines += [_rule(judged.path, record) for record in judged.rule_records]
    lines.append(_result_record(verdict))
    return "".join(
        json.dumps(line, separators=(",", ":"), ensure_ascii=False) + "\n"
        for line in lines
    )


def _run_record(verdict: Verdict) -> dict[str, Any]:
    """Make the record that opens the trail.

    Args:
        verdict: The verdict.

    Returns:
        The record.
    """
    return {
        _RECORD: "run",
        "checker": verdict.identity.checker,
        "checkerVersion": verdict.identity.checker_version,
        "standardVersion": verdict.identity.standard_version,
        "constitutionVersion": verdict.identity.constitution_version,
        "parser": {
            "name": verdict.identity.parser_name,
            "version": verdict.identity.parser_version,
        },
        "catalogueSha256": verdict.catalogue_sha256,
        "config": verdict.config,
        "rulesInStandard": verdict.rules_in_standard,
        "rulesChecked": verdict.rules_checked,
    }


def _file_record(judged: FileVerdict) -> dict[str, Any]:
    """Make the record of one file.

    Args:
        judged: The verdict on one file.

    Returns:
        The record.
    """
    return {
        _RECORD: "file",
        _PATH: judged.path,
        "sha256": judged.facts.sha256,
        "bytes": judged.facts.size,
        "tier": judged.tier,
        "parsed": judged.facts.parsed,
    }


def _result_record(verdict: Verdict) -> dict[str, Any]:
    """Make the record that closes the trail.

    Args:
        verdict: The verdict.

    Returns:
        The record.
    """
    return {
        _RECORD: _RESULT,
        _RESULT: verdict.result,
        "files": len(verdict.files),
        _FINDINGS: sum(len(judged.findings) for judged in verdict.files),
        "verdictSha256": hashlib.sha256(
            verdict.render_json().encode("utf-8")
        ).hexdigest(),
    }


def _rule(path: str, record: RuleRecord) -> dict[str, Any]:
    """Make the record of one rule on one file.

    Args:
        path: The path of the file.
        record: What one rule did.

    Returns:
        The record.
    """
    out: dict[str, Any] = {
        _RECORD: "rule",
        _PATH: path,
        "rule": record.rule,
        "stage": record.stage,
        "outcome": record.outcome,
    }
    if record.outcome == NOT_APPLICABLE:
        out["reason"] = record.reason
    else:
        out[_FINDINGS] = len(record.at)
        if record.outcome == FINDINGS:
            out["at"] = [[line, column] for line, column in record.at]
    return out
