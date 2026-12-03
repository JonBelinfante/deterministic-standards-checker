# python-kind: library
"""What `rules`, `explain` and `version` print: the binary describing itself (PRD F10, AC5)."""
from __future__ import annotations

__all__ = [
    "PROFILE_WORDS",
    "TIER_WORDS",
    "entries",
    "explain_json",
    "explain_text",
    "find",
    "list_json",
    "list_text",
    "version_text",
]

import json
from typing import Any

from bashcheck.catalogue import Catalogue
import bashcheck.version as version

TIER_WORDS = {
    "all": "all scripts",
    "medium": "medium and large scripts",
    "large": "large scripts only",
}
PROFILE_WORDS = {"A": "file and fragment", "F": "file"}


def entries(catalogue: Catalogue, implemented: set) -> list[dict[str, Any]]:
    """Every rule, in the order of the standard, with whether it has code."""
    return [
        {
            "id": rule.id,
            "principles": [
                {"id": principle, "name": catalogue.principles[principle].name}
                for principle in rule.principles
            ],
            "text": rule.text,
            "why": rule.why,
            "fix": rule.fix,
            "profile": PROFILE_WORDS[rule.profile],
            "tiers": rule.tiers,
            "implemented": rule.id in implemented,
        }
        for rule in catalogue.rules
    ]


def find(items: list[dict[str, Any]], rule_id: str) -> dict[str, Any] | None:
    wanted = rule_id.strip().upper()
    if not wanted.startswith("BSH-"):
        wanted = "BSH-" + wanted
    return next((entry for entry in items if entry["id"] == wanted), None)


def _json(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def list_json(catalogue: Catalogue, items: list[dict[str, Any]]) -> str:
    return _json(
        {
            "standard": {
                "name": catalogue.standard_name,
                "version": catalogue.standard_version,
            },
            "constitutionVersion": catalogue.constitution_version,
            "rules": items,
        }
    )


def list_text(catalogue: Catalogue, items: list[dict[str, Any]]) -> str:
    done = sum(entry["implemented"] for entry in items)
    out = [
        f"{catalogue.standard_name} version {catalogue.standard_version} | constitution version "
        f"{catalogue.constitution_version} | {len(items)} rules, {done} implemented\n\n"
    ]
    for entry in items:
        ids = ",".join(principle["id"] for principle in entry["principles"])
        out.append(
            f"{' ' if entry['implemented'] else '-'} {entry['id']}  {ids:<7} {entry['text']}\n"
        )
    out.append(
        "\n- = not yet implemented. Run `bash-check explain RULE-ID` for the reason and the fix.\n"
    )
    return "".join(out)


def explain_text(entry: dict[str, Any]) -> str:
    principles = ", ".join(
        f"{principle['id']} {principle['name']}"
        for principle in entry["principles"]
    )
    status = "implemented" if entry["implemented"] else "not yet implemented"
    return (
        f"{entry['id']}  ({principles})\n  Rule: {entry['text']}\n  Why: {entry['why']}\n  Fix: {entry['fix']}\n"
        f"  Applies to: {TIER_WORDS[entry['tiers']]}; {entry['profile']}\n  Status: {status}\n"
    )


def explain_json(entry: dict[str, Any]) -> str:
    return _json(entry)


def version_text(catalogue: Catalogue, built: int) -> str:
    return (
        f"{version.NAME} {version.VERSION}\n{catalogue.standard_name} version {catalogue.standard_version}\n"
        f"constitution version {catalogue.constitution_version}\nparser {version.PARSER_NAME} {version.PARSER_VERSION}\n"
        f"rules implemented {built} of {len(catalogue.rules)}\n"
    )
