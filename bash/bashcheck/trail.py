# python-kind: library
"""The trail: a record of every rule execution on every file (decision 017,
PRD F11 and AC22).

It is one more rendering of the same `Verdict`, like the text and JSON
forms, so it cannot disagree with them. It holds no time, host, user,
environment value or absolute path, so the same inputs give the same
trail byte for byte.

One JSON object per line, in a fixed order: a `run` record; then for
each file a `file` record and a `rule` record for each rule in ID order;
then a `result` record.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from bashcheck.verdict import FINDINGS, NOT_APPLICABLE, RuleRecord, Verdict

RECORD_KEYS = {
    "run": [
        "record",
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
    "file": ["record", "path", "sha256", "bytes", "tier", "parsed"],
    "result": ["record", "result", "files", "findings", "verdictSha256"],
}


def render(verdict: Verdict) -> str:
    """The trail for a verdict: JSON Lines, ending with a newline."""
    lines: list[dict[str, Any]] = [
        {
            "record": "run",
            "checker": verdict.checker,
            "checkerVersion": verdict.checker_version,
            "standardVersion": verdict.standard_version,
            "constitutionVersion": verdict.constitution_version,
            "parser": {
                "name": verdict.parser_name,
                "version": verdict.parser_version,
            },
            "catalogueSha256": verdict.catalogue_sha256,
            "config": verdict.config,
            "rulesInStandard": verdict.rules_in_standard,
            "rulesChecked": verdict.rules_checked,
        }
    ]
    for f in verdict.files:
        lines.append(
            {
                "record": "file",
                "path": f.path,
                "sha256": f.sha256,
                "bytes": f.size,
                "tier": f.tier,
                "parsed": f.parsed,
            }
        )
        lines += [_rule(f.path, r) for r in f.rule_records]
    lines.append(
        {
            "record": "result",
            "result": verdict.result,
            "files": len(verdict.files),
            "findings": sum(len(f.findings) for f in verdict.files),
            "verdictSha256": hashlib.sha256(
                verdict.render_json().encode("utf-8")
            ).hexdigest(),
        }
    )
    return "".join(
        json.dumps(line, separators=(",", ":"), ensure_ascii=False) + "\n"
        for line in lines
    )


def _rule(path: str, r: RuleRecord) -> dict[str, Any]:
    out: dict[str, Any] = {
        "record": "rule",
        "path": path,
        "rule": r.rule,
        "stage": r.stage,
        "outcome": r.outcome,
    }
    if r.outcome == NOT_APPLICABLE:
        out["reason"] = r.reason
    else:
        out["findings"] = len(r.at)
        if r.outcome == FINDINGS:
            out["at"] = [[line, column] for line, column in r.at]
    return out
