# python-kind: library
"""The rule catalogue: why each rule exists, how to fix it, which principles it serves.

Read from `composecheck/data/rules.json`, the single source of the rule texts (PRD F10, AC5).
A rule class holds none of this; the orchestrator joins the two.

This is the Compose checker's own copy of the pattern; it does not import the Bash checker
(docs/decisions/001-independent-of-bash.md).
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import pkgutil

DEFAULT_PATH = Path(__file__).resolve().parent / "data" / "rules.json"

# The catalogue has the same fields as the Bash one so the two can be
# read alike. Compose has no tiers and no fragment profile, so each of
# these has one value.
TIERS = ("all",)
PROFILES = ("F",)
STAGES = (1, 2, 3, 4)  # input, format, structure, constructs
ID_PREFIX = "CMP-"


class CatalogueError(Exception):
    """rules.json is not valid."""


@dataclass(frozen=True)
class Principle:
    id: str
    name: str


@dataclass(frozen=True)
class RuleInfo:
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
    def __init__(self, data: dict, sha256: str = "") -> None:
        """Check the rule data and index the rules by ID. Data that is malformed, repeats an ID, cites an unknown
        principle, stage, tier or profile, or leaves a text, reason or fix empty is refused (PRD F10)."""
        self.sha256 = sha256
        try:
            self.standard_name: str = data["standard"]["name"]
            self.standard_version: int = data["standard"]["version"]
            self.constitution_version: int = data["constitutionVersion"]
            self.principles: dict[str, Principle] = {
                p["id"]: Principle(p["id"], p["name"]) for p
                in data["principles"]
            }
            self.rules: list[RuleInfo] = [RuleInfo(**r) for r in data["rules"]]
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

    def _check_rule(self, rule: "RuleInfo") -> None:
        """Refuse a rule whose ID, stage, tier, profile or principles are not known, or whose text, reason or fix is empty."""
        if not rule.id.startswith(ID_PREFIX + rule.family + "-"):
            raise CatalogueError(
                f"rule {rule.id}: the ID does not match its family "
                f"{rule.family!r}"
            )
        for label, value, allowed in (
            ("stage", rule.stage, STAGES),
            ("tiers", rule.tiers, TIERS),
            ("profile", rule.profile, PROFILES)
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
        for field in ("text", "why", "fix"):
            if not getattr(rule, field).strip():
                raise CatalogueError(f"rule {rule.id} has no {field}")

    @classmethod
    def load(cls, path: Path | None = None) -> "Catalogue":
        """The catalogue in `path`, or, by default, the one packed with the checker (it also works from a zipapp)."""
        if path is None:
            raw = pkgutil.get_data("composecheck", "data/rules.json")
        else:
            with open(path, "rb") as f:
                raw = f.read()
        return cls(
            json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()
        )

    def rule(self, rule_id: str) -> RuleInfo:
        """A rule by full ID (CMP-STRUCT-001) or short ID (STRUCT-001). KeyError if there is none."""
        full = rule_id if rule_id.startswith(
            ID_PREFIX
        ) else ID_PREFIX + rule_id
        return self._by_id[full]

    def has(self, rule_id: str) -> bool:
        return rule_id in self._by_id
