# python-kind: library
"""What `rules`, `explain` and `version` print (PRD F10, AC5)."""
from __future__ import annotations

__all__ = [
    "PROFILE_WORDS",
    "TIER_WORDS",
    "entries",
    "PrincipleEntry",
    "RuleEntry",
    "explain_json",
    "explain_text",
    "find",
    "list_json",
    "list_text",
    "version_text",
]

import json
from typing import Final, TypedDict

from bashcheck.catalogue import Catalogue
import bashcheck.version as version

TIER_WORDS = {
    "all": "all scripts",
    "medium": "medium and large scripts",
    "large": "large scripts only",
}
PROFILE_WORDS = {"A": "file and fragment", "F": "file"}
_IMPLEMENTED: Final = "implemented"
_RULE_PREFIX = "BSH-"
_ID: Final = "id"
_PRINCIPLES: Final = "principles"


class PrincipleEntry(TypedDict):
    """One principle that a rule serves."""

    id: str
    name: str


class RuleEntry(TypedDict):
    """One rule as `rules` and `explain` describe it."""

    id: str
    principles: list[PrincipleEntry]
    text: str
    why: str
    fix: str
    profile: str
    tiers: str
    implemented: bool


def entries(catalogue: Catalogue, implemented: set[str]) -> list[RuleEntry]:
    """Describe every rule.

    Args:
        catalogue: The rule catalogue.
        implemented: The IDs of the rules that have code.

    Returns:
        The rules in the order of the standard, each saying whether it
        has code.
    """
    return [
        {
            _ID: rule.id,
            _PRINCIPLES: [
                {_ID: principle, "name": catalogue.principles[principle].name}
                for principle in rule.principles
            ],
            "text": rule.text,
            "why": rule.why,
            "fix": rule.fix,
            "profile": PROFILE_WORDS[rule.profile],
            "tiers": rule.tiers,
            _IMPLEMENTED: rule.id in implemented,
        }
        for rule in catalogue.rules
    ]


def find(items: list[RuleEntry], rule_id: str) -> RuleEntry | None:
    """Find the entry of a rule.

    Args:
        items: The entries of the rules.
        rule_id: The ID of a rule, full or short, in any case.

    Returns:
        The entry, or None if there is none.
    """
    wanted = rule_id.strip().upper()
    if not wanted.startswith(_RULE_PREFIX):
        wanted = _RULE_PREFIX + wanted
    return next((entry for entry in items if entry[_ID] == wanted), None)


def _json(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def list_json(catalogue: Catalogue, items: list[RuleEntry]) -> str:
    """Give the rule list as JSON.

    Args:
        catalogue: The rule catalogue.
        items: The entries of the rules.

    Returns:
        The text that `rules --format json` prints.
    """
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


def list_text(catalogue: Catalogue, items: list[RuleEntry]) -> str:
    """Give the rule list as text.

    Args:
        catalogue: The rule catalogue.
        items: The entries of the rules.

    Returns:
        The text that `rules` prints.
    """
    done = sum(entry[_IMPLEMENTED] for entry in items)
    out = [
        f"{catalogue.standard_name} version "
        f"{catalogue.standard_version} | constitution version "
        f"{catalogue.constitution_version} | {len(items)} rules, "
        f"{done} implemented\n\n"
    ]
    for entry in items:
        ids = ",".join(principle[_ID] for principle in entry[_PRINCIPLES])
        out.append(
            f"{' ' if entry['implemented'] else '-'} {entry[_ID]}  "
            f"{ids:<7} {entry['text']}\n"
        )
    out.append(
        "\n- = not yet implemented. Run `bash-check explain RULE-ID` "
        "for the reason and the fix.\n"
    )
    return "".join(out)


def explain_text(entry: RuleEntry) -> str:
    """Explain one rule as text.

    Args:
        entry: The entry of one rule.

    Returns:
        The text that `explain` prints.
    """
    principles = ", ".join(
        f"{principle[_ID]} {principle['name']}"
        for principle in entry[_PRINCIPLES]
    )
    status = _IMPLEMENTED if entry[_IMPLEMENTED] else "not yet implemented"
    return (
        f"{entry[_ID]}  ({principles})\n  Rule: {entry['text']}\n  "
        f"Why: {entry['why']}\n  Fix: {entry['fix']}\n"
        f"  Applies to: {TIER_WORDS[entry['tiers']]}; "
        f"{entry['profile']}\n  Status: {status}\n"
    )


def explain_json(entry: RuleEntry) -> str:
    """Explain one rule as JSON.

    Args:
        entry: The entry of one rule.

    Returns:
        The text that `explain --format json` prints.
    """
    return _json(entry)


def version_text(catalogue: Catalogue, built: int) -> str:
    """Give the version report.

    Args:
        catalogue: The rule catalogue.
        built: The number of rules that have code.

    Returns:
        The text that `version` prints.
    """
    return (
        f"{version.NAME} {version.VERSION}\n{catalogue.standard_name} "
        f"version {catalogue.standard_version}\n"
        f"constitution version {catalogue.constitution_version}\n"
        f"parser {version.PARSER_NAME} {version.PARSER_VERSION}\n"
        f"rules implemented {built} of {len(catalogue.rules)}\n"
    )
