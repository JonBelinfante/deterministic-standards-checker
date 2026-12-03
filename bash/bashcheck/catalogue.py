# python-kind: library
"""The rule catalogue: why each rule exists and how to fix it.

It also holds the principles each rule serves. It is read from
`bashcheck/data/rules.json`, the single source of the rule texts (PRD
F10, AC5). A rule class holds none of this; the orchestrator joins the
two.
"""
from __future__ import annotations

__all__ = [
    "Catalogue",
    "CatalogueError",
    "DEFAULT_PATH",
    "PROFILES",
    "Principle",
    "RuleInfo",
    "TIERS",
]

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import pkgutil

DEFAULT_PATH = Path(__file__).resolve().parent / "data" / "rules.json"

TIERS = ("all", "medium", "large")
PROFILES = ("F", "A")


class CatalogueError(Exception):
    """rules.json is not valid."""


@dataclass(frozen=True)
class Principle:
    """A principle of the constitution.

    Attributes:
        id: The ID of the principle.
        name: The name of the principle.
    """

    id: str
    name: str


@dataclass(frozen=True)
class RuleInfo:
    """The catalogue entry of one rule.

    Attributes:
        id: The full ID of the rule.
        family: The rule family.
        table: The table of the standard that lists it.
        stage: The stage in which it is judged.
        principles: The IDs of the principles it serves.
        text: The text of the rule.
        why: The reason for the rule.
        fix: How to fix a finding.
        profile: The profile code, one of PROFILES.
        tiers: The script sizes it applies to, one of TIERS.
    """

    id: str
    family: str
    table: str
    stage: int
    principles: list[str]
    text: str
    why: str
    fix: str
    profile: str
    tiers: str


class Catalogue:
    """The rules and principles of the standard.

    Attributes:
        sha256: The SHA-256 of the rule data, which says which rule
            texts a result came from (the trail).
        standard_name: The name of the standard.
        standard_version: The version of the standard.
        constitution_version: The version of the constitution.
        principles: The principles by ID.
        rules: The rules in the order of the standard.
    """

    def __init__(self, data: dict[str, object], sha256: str = "") -> None:
        """Check the rule data and index the rules by ID.

        Data that is malformed, repeats an ID, cites an unknown
        principle, tier or profile, or leaves a text, reason or fix
        empty is refused (PRD F10).

        Args:
            data: The parsed rule data.
            sha256: The SHA-256 of the bytes of the rule data.

        Raises:
            CatalogueError: The data is refused.
        """
        # Which rule texts a result came from (the trail).
        self.sha256 = sha256
        try:
            self.standard_name: str = data["standard"]["name"]
            self.standard_version: int = data["standard"]["version"]
            self.constitution_version: int = data["constitutionVersion"]
            self.principles: dict[str, Principle] = {
                principle["id"]: Principle(principle["id"], principle["name"])
                for principle in data["principles"]
            }
            self.rules: list[RuleInfo] = [
                RuleInfo(**entry) for entry in data["rules"]
            ]
        except (KeyError, TypeError) as error:
            raise CatalogueError(
                f"rules.json is malformed: {error}"
            ) from error
        self._by_id: dict[str, RuleInfo] = {}
        for rule in self.rules:
            if rule.id in self._by_id:
                raise CatalogueError(f"rule {rule.id} appears twice")
            self._check_rule(rule)
            self._by_id[rule.id] = rule

    def _check_rule(self, rule: RuleInfo) -> None:
        """Refuse a rule that is incomplete or cites the unknown.

        Args:
            rule: The rule to check.

        Raises:
            CatalogueError: Its tiers, profile or principles are not
                known, or its text, reason or fix is empty.
        """
        for label, value, allowed in (
            ("tiers", rule.tiers, TIERS),
            ("profile", rule.profile, PROFILES),
        ):
            if value not in allowed:
                raise CatalogueError(
                    f"rule {rule.id}: {label} {value!r} is not one of "
                    f"{allowed}"
                )
        for principle in rule.principles:
            if principle not in self.principles:
                raise CatalogueError(
                    f"rule {rule.id} cites unknown principle {principle}"
                )
        for field, wording in (
            ("text", rule.text),
            ("why", rule.why),
            ("fix", rule.fix),
        ):
            if not wording.strip():
                raise CatalogueError(f"rule {rule.id} has no {field}")

    @classmethod
    def load(cls, path: Path | None = None) -> Catalogue:
        """Load a catalogue.

        Args:
            path: The file of rule data, or None for the one packed with
                the checker (which also works from a zipapp).

        Returns:
            The catalogue.
        """
        if path is None:
            raw = pkgutil.get_data("bashcheck", "data/rules.json")
        else:
            with open(path, "rb") as handle:
                raw = handle.read()
        return cls(
            json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()
        )

    def rule(self, rule_id: str) -> RuleInfo:
        """Look up a rule by full or short ID.

        Args:
            rule_id: The ID of a rule, full (BSH-FMT-001) or short
                (FMT-001).

        Returns:
            The rule.

        Raises:
            KeyError: There is no such rule.
        """
        full = rule_id if rule_id.startswith("BSH-") else "BSH-" + rule_id
        return self._by_id[full]

    def has(self, rule_id: str) -> bool:
        """Say whether there is a rule with this full ID.

        Args:
            rule_id: The full ID of the rule.

        Returns:
            True if there is.
        """
        return rule_id in self._by_id
