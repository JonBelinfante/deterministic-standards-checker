# python-kind: library
"""Network and volume rules, and the references to definitions.

They are the references (NETWORK-001, VOLUME-001), label prefixes
(NETWORK-003, VOLUME-003), external volumes (VOLUME-004) and bind mounts
(VOLUME-005). Names are judged in NAMING and *-002 rules.
"""

from __future__ import annotations

__all__ = [
    "Network001",
    "Network003",
    "Volume001",
    "Volume003",
    "Volume004",
    "Volume005",
    "undefined_findings",
]

from composecheck.definitions import (
    attribute,
    DEFAULT_NETWORK,
    defined,
    is_external,
    is_path,
    key_node,
    labels,
    references,
)
from composecheck.rules.base import Finding, Outcome, TreeRule
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.standard import RESERVED_PREFIX
from composecheck.yaml.tree import Node, Scalar, Sequence

NETWORKS = "networks"
VOLUMES = "volumes"


def undefined_findings(tree: Node, section: str) -> list[Finding]:
    """Find the names services use that a section does not define.

    Args:
        tree: The parsed file.
        section: The name of the section.

    Returns:
        A finding for each undefined name.
    """
    names = defined(tree, section)
    found = []
    for name, node in references(tree, section):
        provided = section == NETWORKS and name == DEFAULT_NETWORK
        if name not in names and not provided:
            detail = (
                f"`{name}` is not defined in the top-level `{section}:` "
                "section"
            )
            found.append(Finding(node.line, node.column, detail))
    return found


def _reserved_label_findings(tree: Node, section: str) -> list[Finding]:
    # The labels of the section's definitions with the reserved prefix.
    found = []
    for _, node in defined(tree, section).values():
        found += [
            Finding(
                where.line,
                where.column,
                f"the label `{label}` uses the reserved prefix "
                f"`{RESERVED_PREFIX}`",
            )
            for label, where in labels(node)
            if label.startswith(RESERVED_PREFIX)
        ]
    return found


def _external_volume_findings(tree: Node) -> list[Finding]:
    # What an external volume gives that it cannot.
    found = []
    for name, (_, node) in defined(tree, VOLUMES).items():
        if not is_external(node):
            continue
        for forbidden in ("driver", "driver_opts", "labels"):
            where = key_node(node, forbidden)
            if where is not None:
                detail = (
                    f"the external volume `{name}` cannot give `{forbidden}`"
                )
                found.append(Finding(where.line, where.column, detail))
    return found


def _volume_items(tree: Node) -> list[Node]:
    # The items of every service's `volumes:` list.
    found: list[Node] = []
    for _, service in service_entries(tree):
        volumes = attribute(service, VOLUMES)
        if isinstance(volumes, Sequence):
            found += volumes.items
    return found


def _bind_findings(tree: Node) -> list[Finding]:
    # The bind mount sources that are not relative.
    found = []
    for item in _volume_items(tree):
        source = _bind_source(item)
        if source is None:
            continue
        text, where = source
        if is_path(text) and not text.startswith(("./", "../")):
            detail = "a bind mount source must start with `./` or `../`"
            found.append(Finding(where.line, where.column, detail))
    return found


def _bind_source(item: Node) -> tuple[str, Node] | None:
    # The source text, and the node to report at, of a volume item that
    # can name a host path: `source:target` in the short form, or
    # `source` of a `type: bind` item in the long form.
    if isinstance(item, Scalar) and ":" in item.value:
        return item.value.split(":", 1)[0], item
    kind, source = attribute(item, "type"), attribute(item, "source")
    if not isinstance(kind, Scalar) or kind.value != "bind":
        return None
    if not isinstance(source, Scalar):
        return None
    return source.value, source


class Network001(TreeRule):
    """In a complete file, a network a service names is defined."""

    rule_id = "CMP-NETWORK-001"
    complete_only = True

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the network references.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, undefined_findings(tree, NETWORKS))


class Network003(TreeRule):
    """A network label does not use the reserved prefix."""

    rule_id = "CMP-NETWORK-003"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the network labels.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _reserved_label_findings(tree, NETWORKS))


class Volume001(TreeRule):
    """In a complete file, a named volume that is mounted is defined."""

    rule_id = "CMP-VOLUME-001"
    complete_only = True

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the volume references.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, undefined_findings(tree, VOLUMES))


class Volume003(TreeRule):
    """A volume label does not use the reserved prefix."""

    rule_id = "CMP-VOLUME-003"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the volume labels.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _reserved_label_findings(tree, VOLUMES))


class Volume004(TreeRule):
    """An external volume gives only `external` and `name`.

    It gives no driver, driver_opts or labels.
    """

    rule_id = "CMP-VOLUME-004"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the external volumes.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _external_volume_findings(tree))


class Volume005(TreeRule):
    """A bind mount source is relative: it starts with `./` or `../`."""

    rule_id = "CMP-VOLUME-005"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Judge the bind mounts.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _bind_findings(tree))
