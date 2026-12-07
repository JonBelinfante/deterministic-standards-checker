# python-kind: library
"""The rule catalogue: the reasons, fixes and principles of the rules.

It also holds the targets that each rule applies to. It is read from
`dockerfilecheck/data/rules.json`, the single source of the rule texts
(PRD F10, AC5). A rule class holds none of this, and the orchestrator
joins the two. This is the Dockerfile checker's own copy of the
pattern; it imports neither the Bash nor the Compose checker (decision
003).
"""

from __future__ import annotations

__all__ = [
    "Catalogue",
    "CatalogueError",
    "DEFAULT_PATH",
    "ID_PREFIX",
    "Principle",
    "RuleInfo",
    "STAGES",
    "TARGETS",
]

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import pkgutil

DEFAULT_PATH = Path(__file__).resolve().parent / "data" / "rules.json"

# Decision 006; a Windows profile adds "windows".
TARGETS = ("linux", "any")
# Input, format, structure, constructs (design 4.11).
STAGES = (1, 2, 3, 4)
ID_PREFIX = "DKF-"
ID = "id"
NAME = "name"
ENCODING = "utf-8"


class CatalogueError(Exception):
    """The file rules.json is not valid."""


@dataclass(frozen=True)
class Principle:
    """A principle of the constitution.

    Attributes:
        id: The identifier, such as `P1`.
        name: Its short name.
    """

    id: str
    name: str


@dataclass(frozen=True)
class RuleInfo:
    """What the catalogue holds for one rule.

    Attributes:
        id: The full identifier, such as `DKF-STRUCT-001`.
        family: The family, such as `STRUCT`.
        table: The table of the standard that lists the rule.
        stage: The reporting stage, 1 to 4 (design 4.11).
        principles: The identifiers of the principles it serves.
        text: What the rule requires.
        why: The reason for the rule.
        fix: How to meet the rule.
        targets: The target it applies to: `linux` or `any`.
    """

    id: str
    family: str
    table: str
    stage: int
    principles: list[str]
    text: str
    why: str
    fix: str
    targets: str


class Catalogue:
    """The rules, indexed by identifier.

    Attributes:
        sha256: The hash of the data that was read, or an empty string.
        standard_name: The name of the standard.
        standard_version: Its version, a plain integer.
        constitution_version: The version of the constitution.
        principles: The principles by identifier.
        rules: Every rule, in the order of the data.
        by_id: Every rule, by identifier.
    """

    def __init__(self, data: dict[str, object], sha256: str = "") -> None:
        """Check the rule data and index the rules by ID.

        Data that is malformed, repeats an ID, cites an unknown
        principle, stage or target, or leaves a text, reason or fix
        empty is refused (PRD F10).

        Args:
            data: The decoded `rules.json`.
            sha256: The hash of the bytes it was decoded from.

        Raises:
            CatalogueError: The data is not valid.
        """
        self.sha256 = sha256
        try:
            self.standard_name: str = data["standard"][NAME]
            self.standard_version: int = data["standard"]["version"]
            self.constitution_version: int = data["constitutionVersion"]
            self.principles: dict[str, Principle] = {
                item[ID]: Principle(item[ID], item[NAME])
                for item in data["principles"]
            }
            self.rules: list[RuleInfo] = [
                RuleInfo(**item) for item in data["rules"]
            ]
        except (KeyError, TypeError) as error:
            raise CatalogueError(
                f"rules.json is malformed: {error}"
            ) from error
        self.by_id: dict[str, RuleInfo] = {}
        for rule in self.rules:
            if rule.id in self.by_id:
                raise CatalogueError(f"rule {rule.id} appears twice")
            self.check_rule(rule)
            self.by_id[rule.id] = rule

    def check_rule(self, rule: RuleInfo) -> None:
        """Refuse a rule that has a value that is not known or empty.

        Args:
            rule: The rule.

        Raises:
            CatalogueError: The ID, stage, targets or principles of the
                rule are not known, or its text, reason or fix is empty.
        """
        if not rule.id.startswith(f"{ID_PREFIX}{rule.family}-"):
            raise CatalogueError(
                f"rule {rule.id}: the ID does not match its family "
                f"{rule.family!r}"
            )
        for label, value, allowed in (
            ("stage", rule.stage, STAGES),
            ("targets", rule.targets, TARGETS),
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
        for label, value in (
            ("text", rule.text),
            ("why", rule.why),
            ("fix", rule.fix),
        ):
            if not value.strip():
                raise CatalogueError(f"rule {rule.id} has no {label}")

    @classmethod
    def load(cls, path: Path | None = None) -> Catalogue:
        """Read the catalogue.

        By default it is the one packed with the checker, which also
        works from a zipapp.

        Args:
            path: A rules file (a path or its name), or None for the
                packed one.

        Returns:
            The catalogue.
        """
        if path is None:
            raw = pkgutil.get_data("dockerfilecheck", "data/rules.json")
        else:
            raw = Path(path).read_bytes()
        return cls(json.loads(raw.decode(ENCODING)),
                   hashlib.sha256(raw).hexdigest())

    def rule(self, rule_id: str) -> RuleInfo:
        """Give a rule by full ID (DKF-STRUCT-001) or short ID.

        Args:
            rule_id: The full ID or the short ID, such as `STRUCT-001`.

        Returns:
            The rule.

        Raises:
            KeyError: There is no such rule.
        """
        if rule_id.startswith(ID_PREFIX):
            return self.by_id[rule_id]
        return self.by_id[ID_PREFIX + rule_id]

    def has(self, rule_id: str) -> bool:
        """Say whether a rule is in the catalogue.

        Args:
            rule_id: The full ID.

        Returns:
            Whether the catalogue holds the rule.
        """
        return rule_id in self.by_id
