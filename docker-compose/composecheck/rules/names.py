# python-kind: library
"""Name rules: the DNS label rule, placeholders and labels.

The DNS label rule applies to each kind of name (SERVICE-002,
NETWORK-002, VOLUME-002, SECRET-002, CONFIG-002), and NAMING-001 refuses
placeholders. The names are the keys of each section (F-3, design 4.4).
"""

from __future__ import annotations

__all__ = [
    "Config002",
    "Naming001",
    "Naming002",
    "Naming003",
    "Network002",
    "Secret002",
    "Service002",
    "Volume002",
]

from collections.abc import Callable, Sequence
from itertools import chain
from typing import NamedTuple

from composecheck.definitions import defined, labels
from composecheck.names import dns_label_problem
from composecheck.rules.base import Finding, Outcome, TreeRule
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.standard import (
    NAME_SECTIONS,
    PLACEHOLDER_WORDS,
    RESERVED_PREFIX,
)
from composecheck.yaml.tree import Mapping, Node, Scalar

SERVICES = "services"
LABEL_PARTS = 3


def _names_in(tree: Node, section: str) -> list[Scalar]:
    # The keys of one section.
    if section == SERVICES:
        return [key for key, _ in service_entries(tree)]
    if not isinstance(tree, Mapping):
        return []
    value = tree.get(section)
    if not isinstance(value, Mapping):
        return []
    return [key for key, _ in value.entries]


def _judge(
    tree: Node,
    sections: Sequence[str],
    problem: Callable[[str], str | None],
) -> Outcome:
    # Judge every name of the sections; not applicable with no names.
    keys = list(
        chain.from_iterable(_names_in(tree, section) for section in sections)
    )
    if not keys:
        return Outcome()
    findings = []
    for key in keys:
        reason = problem(key.value)
        if reason:
            findings.append(
                Finding(key.line, key.column, f"`{key.value}` {reason}")
            )
    return Outcome(True, findings)


def _placeholder_problem(name: str) -> str | None:
    # Why a name says nothing.
    if len(name) == 1:
        return "is a single character; name what it is"
    if name.lower() in PLACEHOLDER_WORDS:
        return "is a placeholder word; name what it is"
    return None


class Service002(TreeRule):
    """A service name is a DNS label name."""

    rule_id = "CMP-SERVICE-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the service names.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _judge(tree, (SERVICES,), dns_label_problem)


class Network002(TreeRule):
    """A top-level network name is a DNS label name."""

    rule_id = "CMP-NETWORK-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the network names.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _judge(tree, ("networks",), dns_label_problem)


class Volume002(TreeRule):
    """A top-level volume name is a DNS label name."""

    rule_id = "CMP-VOLUME-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the volume names.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _judge(tree, ("volumes",), dns_label_problem)


class Secret002(TreeRule):
    """A top-level secret name is a DNS label name."""

    rule_id = "CMP-SECRET-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the secret names.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _judge(tree, ("secrets",), dns_label_problem)


class Config002(TreeRule):
    """A top-level config name is a DNS label name."""

    rule_id = "CMP-CONFIG-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the config names.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _judge(tree, ("configs",), dns_label_problem)


class Naming001(TreeRule):
    """A name is not a single character and not a placeholder word.

    This holds in any of the five sections.
    """

    rule_id = "CMP-NAMING-001"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the names of every section.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return _judge(tree, NAME_SECTIONS, _placeholder_problem)


class _Label(NamedTuple):
    # A label name and where it is written.
    name: str
    node: Scalar


def _label_problems(label: _Label) -> list[Finding]:
    # What is wrong with the shape of one label name.
    node = label.node
    parts = label.name.split(".")
    if len(parts) < LABEL_PARTS:
        detail = (
            f"the label `{label.name}` needs at least three dot-separated "
            "parts"
        )
        return [Finding(node.line, node.column, detail)]
    found = []
    for part in parts:
        reason = dns_label_problem(part)
        if reason:
            detail = f"the label `{label.name}`: the part `{part}` {reason}"
            found.append(Finding(node.line, node.column, detail))
    return found


def _service_labels(tree: Node) -> list[_Label]:
    # The labels of the services.
    pairs = chain.from_iterable(
        labels(service) for _, service in service_entries(tree)
    )
    return [_Label(name, node) for name, node in pairs]


def _all_labels(tree: Node) -> list[_Label]:
    # The labels of services, top-level networks and top-level volumes.
    found = _service_labels(tree)
    for section in ("networks", "volumes"):
        for _, node in defined(tree, section).values():
            found += [_Label(name, where) for name, where in labels(node)]
    return found


class Naming002(TreeRule):
    """A label key has at least three parts, each a DNS label name.

    The labels are those of a service, network or volume.
    """

    rule_id = "CMP-NAMING-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the shape of each label name.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = []
        for label in _all_labels(tree):
            found += _label_problems(label)
        return Outcome(True, found)


class Naming003(TreeRule):
    """A service label does not use the reserved prefix.

    The prefix is `com.docker.compose.`.
    """

    rule_id = "CMP-NAMING-003"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the prefix of each service label.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        found = [
            Finding(
                label.node.line,
                label.node.column,
                f"the label `{label.name}` uses the reserved prefix",
            )
            for label in _service_labels(tree)
            if label.name.startswith(RESERVED_PREFIX)
        ]
        return Outcome(True, found)
