# python-kind: library
"""The rule catalogue of the checker.

It holds the text, reason, fix, principles and profiles of each rule. It
is read from `javacheck/data/rules.json`, the single source of the
rule texts (PRD F10, AC5). A rule class holds none of this, and the
orchestrator joins the two. This is the Java checker's own copy of the
pattern. It imports none of the other checkers.
"""

__all__ = [
    "Catalogue",
    "CatalogueError",
    "ID_PREFIX",
    "PROFILE_LETTERS",
    "Principle",
    "RuleInfo",
    "STAGES",
]

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import pkgutil
from typing import Self

ID = "id"

ID_PREFIX = "JAV-"
PROFILE_LETTERS = ("A", "L", "T")
STAGES = (1, 2, 3, 4)


class CatalogueError(Exception):
    """The rule data is not valid."""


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
        id: The full identifier, such as `JAV-DOC-001`.
        family: The family, such as `DOC`.
        stage: The reporting stage, 1 to 4 (design 4.9).
        principles: The identifiers of the principles it serves.
        text: What the rule requires.
        why: The reason for the rule.
        fix: How to meet the rule.
        profiles: The profile letters it applies to: A, L or T.
    """

    id: str
    family: str
    stage: int
    principles: tuple[str, ...]
    text: str
    why: str
    fix: str
    profiles: tuple[str, ...]


class Catalogue:
    """The rules, indexed by identifier.

    It also holds the standard that they belong to.

    Attributes:
        standard_name: The name of the standard.
        standard_version: Its version, a plain integer.
        constitution_version: The version of the constitution.
        principles: The principles by identifier.
        rules: Every rule, in the order of the data.
        sha256: The hash of the data that was read, or an empty string.
        by_id: Every rule, by identifier.
    """

    def __init__(self, data: dict[str, object], sha256: str = "") -> None:
        """Check the rule data and index the rules.

        Data that is malformed, repeats an identifier, cites an unknown
        principle, stage or profile, or leaves a text, reason or fix
        empty is refused (PRD F10).

        Args:
            data: The decoded `rules.json`.
            sha256: The hash of the bytes it was decoded from.

        Raises:
            CatalogueError: The data is not valid.
        """
        self.sha256 = sha256
        try:
            self.standard_name: str = data["standard"]["name"]
            self.standard_version: int = data["standard"]["version"]
            self.constitution_version: int = data["constitutionVersion"]
            self.principles = {
                item[ID]: Principle(item[ID], item["name"])
                for item in data["principles"]
            }
            self.rules = [make_rule(item) for item in data["rules"]]
        except (KeyError, TypeError) as error:
            message = f"rules.json is malformed: {error}"
            raise CatalogueError(message) from error
        self.by_id: dict[str, RuleInfo] = {}
        for rule in self.rules:
            if rule.id in self.by_id:
                raise CatalogueError(f"rule {rule.id} appears twice")
            self.check_rule(rule)
            self.by_id[rule.id] = rule

    def check_rule(self, rule: RuleInfo) -> None:
        """Refuse a rule with an unknown value or an empty text.

        Args:
            rule: The rule.
        """
        if not rule.id.startswith(f"{ID_PREFIX}{rule.family}-"):
            raise CatalogueError(
                f"rule {rule.id}: the ID does not match "
                f"its family {rule.family!r}"
            )
        if rule.stage not in STAGES:
            raise CatalogueError(
                f"rule {rule.id}: stage {rule.stage!r} "
                f"is not one of {STAGES}"
            )
        if not rule.principles:
            raise CatalogueError(f"rule {rule.id} cites no principle")
        for principle in rule.principles:
            if principle not in self.principles:
                raise CatalogueError(
                    f"rule {rule.id} cites unknown " f"principle {principle}"
                )
        self.check_profiles(rule)
        texts = (("text", rule.text), ("why", rule.why), ("fix", rule.fix))
        for name, value in texts:
            if not value.strip():
                raise CatalogueError(f"rule {rule.id} has no {name}")

    def check_profiles(self, rule: RuleInfo) -> None:
        """Refuse a rule with no profile, or one that is not A, L or T.

        Args:
            rule: The rule.
        """
        if not rule.profiles:
            raise CatalogueError(f"rule {rule.id} has no profile")
        for letter in rule.profiles:
            if letter not in PROFILE_LETTERS:
                raise CatalogueError(
                    f"rule {rule.id}: profile {letter!r} "
                    f"is not one of {PROFILE_LETTERS}"
                )

    @classmethod
    def load(cls, path: Path | None = None) -> Self:
        """Read the catalogue.

        Args:
            path: A `rules.json` file. By default the one packed with
                the checker is read, which also works from a single
                file.

        Returns:
            The catalogue.

        Raises:
            CatalogueError: The data is not valid.
        """
        if path is None:
            raw = pkgutil.get_data("javacheck", "data/rules.json") or b""
        else:
            raw = path.read_bytes()
        try:
            data = json.loads(raw.decode("utf-8"))
        except ValueError as error:
            message = f"rules.json is not JSON: {error}"
            raise CatalogueError(message) from error
        return cls(data, hashlib.sha256(raw).hexdigest())

    def rule(self, rule_id: str) -> RuleInfo:
        """Find a rule by full identifier or by short identifier.

        Args:
            rule_id: `JAV-DOC-001` or `DOC-001`.

        Returns:
            The rule.

        Raises:
            KeyError: There is no such rule.
        """
        if not rule_id.startswith(ID_PREFIX):
            rule_id = ID_PREFIX + rule_id
        return self.by_id[rule_id]

    def has(self, rule_id: str) -> bool:
        """Say whether a rule has this full identifier.

        Args:
            rule_id: The rule id.

        Returns:
            True when a rule has this full identifier.
        """
        return rule_id in self.by_id


def make_rule(item: dict[str, object]) -> RuleInfo:
    """Build a rule from one entry of the data.

    Args:
        item: The item.

    Returns:
        A rule from one entry of the data.
    """
    return RuleInfo(
        id=item[ID],
        family=item["family"],
        stage=item["stage"],
        principles=tuple(item["principles"]),
        text=item["text"],
        why=item["why"],
        fix=item["fix"],
        profiles=tuple(item["profiles"]),
    )
