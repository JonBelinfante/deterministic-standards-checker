# python-kind: library
"""What `rules`, `explain` and `version` print: the binary describing itself (PRD F10, AC5)."""
from __future__ import annotations

import json
from typing import Any, Optional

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
            "id": r.id,
            "principles": [
                {"id": p, "name": catalogue.principles[p].name}
                for p in r.principles
            ],
            "text": r.text,
            "why": r.why,
            "fix": r.fix,
            "profile": PROFILE_WORDS[r.profile],
            "tiers": r.tiers,
            "implemented": r.id in implemented,
        }
        for r in catalogue.rules
    ]


def find(
    items: list[dict[str, Any]], rule_id: str
) -> Optional[dict[str, Any]]:
    wanted = rule_id.strip().upper()
    if not wanted.startswith("BSH-"):
        wanted = "BSH-" + wanted
    return next((e for e in items if e["id"] == wanted), None)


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
    done = sum(e["implemented"] for e in items)
    out = [
        f"{catalogue.standard_name} version {catalogue.standard_version} | constitution version "
        f"{catalogue.constitution_version} | {len(items)} rules, {done} implemented\n\n"
    ]
    for e in items:
        ids = ",".join(p["id"] for p in e["principles"])
        out.append(
            f"{' ' if e['implemented'] else '-'} {e['id']}  {ids:<7} {e['text']}\n"
        )
    out.append(
        "\n- = not yet implemented. Run `bash-check explain RULE-ID` for the reason and the fix.\n"
    )
    return "".join(out)


def explain_text(e: dict[str, Any]) -> str:
    principles = ", ".join(f"{p['id']} {p['name']}" for p in e["principles"])
    status = "implemented" if e["implemented"] else "not yet implemented"
    return (
        f"{e['id']}  ({principles})\n  Rule: {e['text']}\n  Why: {e['why']}\n  Fix: {e['fix']}\n"
        f"  Applies to: {TIER_WORDS[e['tiers']]}; {e['profile']}\n  Status: {status}\n"
    )


def explain_json(e: dict[str, Any]) -> str:
    return _json(e)


def version_text(catalogue: Catalogue, built: int) -> str:
    return (
        f"{version.NAME} {version.VERSION}\n{catalogue.standard_name} version {catalogue.standard_version}\n"
        f"constitution version {catalogue.constitution_version}\nparser {version.PARSER_NAME} {version.PARSER_VERSION}\n"
        f"rules implemented {built} of {len(catalogue.rules)}\n"
    )
