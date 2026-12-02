# python-kind: library
"""Name rules: the DNS label rule for each kind of name (SERVICE-002, NETWORK-002, VOLUME-002, SECRET-002,
CONFIG-002) and the placeholder rule (NAMING-001). The names are the keys of each section (F-3, design 4.4)."""

from __future__ import annotations

from typing import Callable, Sequence

from composecheck.definitions import defined, labels
from composecheck.names import dns_label_problem
from composecheck.rules.base import Finding, Outcome, TreeRule
from composecheck.services import service_entries
from composecheck.standard import PLACEHOLDER_WORDS, RESERVED_PREFIX
from composecheck.yaml.tree import Mapping


def names_in(tree, section: str) -> list:
    if section == "services":
        return [key for key, _ in service_entries(tree)]
    if not isinstance(tree, Mapping):
        return []
    value = tree.get(section)
    if not isinstance(value, Mapping):
        return []
    return [key for key, _ in value.entries]


def judge(
    tree, sections: Sequence[str], problem: Callable[[str], str | None]
) -> Outcome:
    keys = [key for section in sections for key in names_in(tree, section)]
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


def placeholder_problem(name: str) -> str | None:
    if len(name) == 1:
        return "is a single character; name what it is"
    if name.lower() in PLACEHOLDER_WORDS:
        return "is a placeholder word; name what it is"
    return None


class Service002(TreeRule):
    """A service name is a DNS label name."""

    id = "CMP-SERVICE-002"

    def check_tree(self, tree, source):
        return judge(tree, ("services",), dns_label_problem)


class Network002(TreeRule):
    """A top-level network name is a DNS label name."""

    id = "CMP-NETWORK-002"

    def check_tree(self, tree, source):
        return judge(tree, ("networks",), dns_label_problem)


class Volume002(TreeRule):
    """A top-level volume name is a DNS label name."""

    id = "CMP-VOLUME-002"

    def check_tree(self, tree, source):
        return judge(tree, ("volumes",), dns_label_problem)


class Secret002(TreeRule):
    """A top-level secret name is a DNS label name."""

    id = "CMP-SECRET-002"

    def check_tree(self, tree, source):
        return judge(tree, ("secrets",), dns_label_problem)


class Config002(TreeRule):
    """A top-level config name is a DNS label name."""

    id = "CMP-CONFIG-002"

    def check_tree(self, tree, source):
        return judge(tree, ("configs",), dns_label_problem)


class Naming001(TreeRule):
    """A name is not a single character and not a placeholder word, in any of the five sections."""

    id = "CMP-NAMING-001"

    def check_tree(self, tree, source):
        return judge(
            tree,
            ("services", "networks", "volumes", "secrets", "configs"),
            placeholder_problem
        )


def label_problems(label: str, node):
    parts = label.split(".")
    if len(parts) < 3:
        return [
            Finding(
                node.line,
                node.column,
                f"the label `{label}` needs at least three dot-separated parts"
            )
        ]
    found = []
    for part in parts:
        reason = dns_label_problem(part)
        if reason:
            found.append(
                Finding(
                    node.line,
                    node.column,
                    f"the label `{label}`: the part `{part}` {reason}"
                )
            )
    return found


def all_labels(tree):
    """Labels of services, top-level networks and top-level volumes: (label, node, is_service)."""
    found = []
    for _, service in service_entries(tree):
        found += [(label, node, True) for label, node in labels(service)]
    for section in ("networks", "volumes"):
        for _, (_, node) in defined(tree, section).items():
            found += [(label, where, False) for label, where in labels(node)]
    return found


class Naming002(TreeRule):
    """A label key of a service, network or volume has at least three dot-separated parts, each a DNS label name."""

    id = "CMP-NAMING-002"

    def check_tree(self, tree, source):
        found = []
        for label, node, _ in all_labels(tree):
            found += label_problems(label, node)
        return Outcome(True, found)


class Naming003(TreeRule):
    """A service label does not start with the reserved `com.docker.compose.` prefix."""

    id = "CMP-NAMING-003"

    def check_tree(self, tree, source):
        found = []
        for label, node in [
            pair for _,
            service in service_entries(tree) for pair in labels(service)
        ]:
            if label.startswith(RESERVED_PREFIX):
                found.append(
                    Finding(
                        node.line,
                        node.column,
                        f"the label `{label}` uses the reserved prefix"
                    )
                )
        return Outcome(True, found)
