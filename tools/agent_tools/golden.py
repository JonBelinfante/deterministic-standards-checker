# python-kind: library
"""Where a rule's golden samples are, for the tools that read them."""

from __future__ import annotations

__all__ = ["Sample", "folder_of", "samples"]

from dataclasses import dataclass
from pathlib import Path
import re

from tools.agent_tools import common

KINDS = ("pass", "fail")
RULE_ID = re.compile(r"[A-Z]+-[A-Z]+-\d{3}")


@dataclass(frozen=True)
class Sample:
    """One golden sample.

    Attributes:
        kind: Either pass or fail.
        path: The sample file.
    """

    kind: str
    path: Path

    @property
    def name(self) -> str:
        """The sample as `kind/file`.

        Returns:
            The path inside the rule's folder.
        """
        return f"{self.kind}/{self.path.name}"


def folder_of(root: Path, flavour: common.Flavour, rule: str) -> Path:
    """Find the folder that holds a rule's golden samples.

    Args:
        root: The repository root.
        flavour: The flavour of the rule.
        rule: The full rule identifier.

    Returns:
        The folder. It may not exist.

    Raises:
        UsageError: The identifier is not one of the flavour's.
    """
    if not RULE_ID.fullmatch(rule) or not rule.startswith(flavour.rule_prefix):
        message = f"not a {flavour.name} rule identifier: {rule}"
        raise common.UsageError(message)
    return root / flavour.folder / "testdata" / "golden" / rule


def samples(folder: Path, flavour: common.Flavour) -> list[Sample]:
    """List a rule's samples, passing ones first, each kind sorted.

    Args:
        folder: The rule's golden folder.
        flavour: The flavour of the rule.

    Returns:
        The samples.
    """
    found: list[Sample] = []
    for kind in KINDS:
        paths = _files(folder / kind, flavour.suffix)
        found += [Sample(kind, path) for path in paths]
    return found


def _files(folder: Path, suffix: str) -> list[Path]:
    return sorted(folder.glob(f"*{suffix}"))
