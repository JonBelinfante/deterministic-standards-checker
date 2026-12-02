# python-kind: library
"""LAYOUT rules: the canonical order of the top-level sections (LAYOUT-001) and of a service's keys (LAYOUT-002)
(PRD section 14; decision 008). A key that is not in the list may appear anywhere."""

from __future__ import annotations

from typing import Callable

from composecheck.rules.base import (
    Finding,
    Outcome,
    Rule,
    ServiceRule,
    TreeRule,
)
from composecheck.sources import SourceFile
from composecheck.standard import (
    EXTENSION_PREFIX,
    SERVICE_ORDER,
    TOP_LEVEL_ORDER,
)
from composecheck.yaml.tree import Mapping


def _out_of_order(entries, rank: Callable[[str], int | None]):
    """Each (key, name) whose rank is lower than a rank already seen, with the key it should come before."""
    found = []
    highest = None  # (rank, name) of the latest-ranked key so far
    for key, name in entries:
        position = rank(name)
        if position is None:
            continue
        if highest is not None and position < highest[0]:
            found.append((key, name, highest[1]))
        elif highest is None or position > highest[0]:
            highest = (position, name)
    return found


def _top_rank(name: str) -> int | None:
    if name.startswith(EXTENSION_PREFIX):
        return 0
    if name in TOP_LEVEL_ORDER:
        return TOP_LEVEL_ORDER.index(name) + 1
    return None


def _service_rank(name: str) -> int | None:
    if name in SERVICE_ORDER:
        return SERVICE_ORDER.index(name) + 1
    return None


class Layout001(TreeRule):
    """The top-level keys that are present appear in the order services, networks, volumes, configs, secrets, with
    the `x-` keys first."""

    id = "CMP-LAYOUT-001"

    def check_tree(self, tree, source: SourceFile) -> Outcome:
        if not isinstance(tree, Mapping):
            return Outcome(True)
        entries = [(key, key.value) for key, _ in tree.entries]
        return Outcome(True, [
            Finding(
                key.line, key.column, f"`{name}` must come before `{earlier}`"
            )
            for key, name, earlier in _out_of_order(entries, _top_rank)
        ])


class Layout002(ServiceRule):
    """The keys of a service that are present appear in the order of the standard's list."""

    id = "CMP-LAYOUT-002"

    def check_service(self, name, service, source: SourceFile) -> Outcome:
        entries = [(key, key.value) for key, _ in service.entries]
        return Outcome(True, [
            Finding(
                key.line,
                key.column,
                f"`{key_name}` must come before `{earlier}`"
            )
            for key, key_name, earlier in _out_of_order(entries, _service_rank)
        ])
