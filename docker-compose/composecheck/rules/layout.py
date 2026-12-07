# python-kind: library
"""LAYOUT rules: the canonical order of sections and keys.

LAYOUT-001 orders the top-level sections and LAYOUT-002 the keys of a
service (PRD section 14; decision 008). A key that is not in the list
may appear anywhere.
"""

from __future__ import annotations

__all__ = ["Layout001", "Layout002"]

from collections.abc import Callable

from composecheck.rules.base import Finding, Outcome, ServiceRule, TreeRule
from composecheck.sources import SourceFile
from composecheck.standard import (
    EXTENSION_PREFIX,
    SERVICE_ORDER,
    TOP_LEVEL_ORDER,
)
from composecheck.yaml.tree import Mapping, Node


def _out_of_order(
    mapping: Mapping, rank: Callable[[str], int | None]
) -> list[Finding]:
    # A finding for each key whose rank is lower than a rank already
    # seen, naming the key it should come before.
    found = []
    # The rank and name of the latest-ranked key so far.
    highest: tuple[int, str] | None = None
    for key, _ in mapping.entries:
        position = rank(key.value)
        if position is None:
            continue
        if highest is not None and position < highest[0]:
            detail = f"`{key.value}` must come before `{highest[1]}`"
            found.append(Finding(key.line, key.column, detail))
        elif highest is None or position > highest[0]:
            highest = (position, key.value)
    return found


def _top_rank(name: str) -> int | None:
    # Where a top-level key belongs.
    if name.startswith(EXTENSION_PREFIX):
        return 0
    if name in TOP_LEVEL_ORDER:
        return TOP_LEVEL_ORDER.index(name) + 1
    return None


def _service_rank(name: str) -> int | None:
    # Where a key of a service belongs.
    if name in SERVICE_ORDER:
        return SERVICE_ORDER.index(name) + 1
    return None


class Layout001(TreeRule):
    """The top-level keys that are present are in the standard's order.

    The order is services, networks, volumes, configs, secrets, with the
    `x-` keys first.
    """

    rule_id = "CMP-LAYOUT-001"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the order of the top-level keys.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if not isinstance(tree, Mapping):
            return Outcome(True)
        return Outcome(True, _out_of_order(tree, _top_rank))


class Layout002(ServiceRule):
    """The keys of a service are in the order of the standard's list."""

    rule_id = "CMP-LAYOUT-002"

    def check_service(
        self, name: str, service: Mapping, source: SourceFile
    ) -> Outcome:
        """Judge the order of the keys of one service.

        Args:
            name: The name of the service.
            service: Its mapping.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _out_of_order(service, _service_rank))
