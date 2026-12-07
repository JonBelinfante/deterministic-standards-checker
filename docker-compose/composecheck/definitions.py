# python-kind: library
"""Top-level definitions and the names services refer to.

They are the networks, volumes, secrets and configs (F-6; design 4.4).
This is a shared fact. It reads the tree and judges nothing.
"""

from __future__ import annotations

__all__ = [
    "DEFAULT_NETWORK",
    "SECTIONS",
    "attribute",
    "defined",
    "is_external",
    "is_path",
    "key_node",
    "labels",
    "references",
]

from composecheck.services import service_entries
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence

SECTIONS = ("networks", "volumes", "secrets", "configs")
PATH_STARTS = ("/", "~", ".")
# Compose always provides it; it need not be defined.
DEFAULT_NETWORK = "default"
NETWORKS = "networks"
VOLUMES = "volumes"
SOURCE = "source"


def attribute(node: Node | None, name: str) -> Node | None:
    """Read one entry of a node that may be a mapping.

    Args:
        node: The node.
        name: The key.

    Returns:
        The value, or None when there is none.
    """
    return node.get(name) if isinstance(node, Mapping) else None


def key_node(node: Node | None, name: str) -> Scalar | None:
    """Find the node of one key of a node that may be a mapping.

    Args:
        node: The node.
        name: The key.

    Returns:
        The key's node, or None when there is none.
    """
    if isinstance(node, Mapping):
        for key, _ in node.entries:
            if key.value == name:
                return key
    return None


def defined(
    tree: Node | None, section: str
) -> dict[str, tuple[Scalar, Node]]:
    """Read the top-level entries of a section.

    Args:
        tree: The parsed file.
        section: The name of the section.

    Returns:
        Each name with its key and value; empty when there are none.
    """
    value = attribute(tree, section)
    if not isinstance(value, Mapping):
        return {}
    return {key.value: (key, node) for key, node in value.entries}


def is_external(node: Node | None) -> bool:
    """Say whether a definition is external.

    Args:
        node: The definition.

    Returns:
        True when it says `external: true`.
    """
    value = attribute(node, "external")
    return isinstance(value, Scalar) and value.value == "true"


def is_path(text: str) -> bool:
    """Say whether a volume source is a path rather than a name.

    Args:
        text: The source.

    Returns:
        True when it starts like a path.
    """
    return text.startswith(PATH_STARTS)


def labels(node: Node | None) -> list[tuple[str, Scalar]]:
    """Read the label names of a definition, in map or list form.

    Args:
        node: The definition.

    Returns:
        Each name with the node where it is written.
    """
    value = attribute(node, "labels")
    if isinstance(value, Mapping):
        return [(key.value, key) for key, _ in value.entries]
    if isinstance(value, Sequence):
        return [
            (item.value.split("=", 1)[0], item)
            for item in value.items
            if isinstance(item, Scalar)
        ]
    return []


def references(tree: Node | None, section: str) -> list[tuple[str, Scalar]]:
    """Find the names each service refers to in a section.

    Both the short and the long syntax are read. An anonymous volume and
    a bind mount are not names; a volume of type volume is.

    Args:
        tree: The parsed file.
        section: The name of the section.

    Returns:
        Each name with the node where it is written.
    """
    found = []
    for _, service in service_entries(tree):
        items = attribute(service, section)
        if isinstance(items, Mapping) and section == NETWORKS:
            found += [(key.value, key) for key, _ in items.entries]
        if isinstance(items, Sequence):
            for item in items.items:
                found += _names_in(section, item)
    return found


def _volume_names(item: Node) -> list[tuple[str, Scalar]]:
    # The named volume that a `volumes:` item mounts: `name:/path` in
    # the short form, `type: volume` in the long form.
    if not isinstance(item, Scalar):
        return _long_volume_name(item)
    if ":" not in item.value:
        return []
    source = item.value.split(":", 1)[0]
    return [] if not source or is_path(source) else [(source, item)]


def _long_volume_name(item: Node) -> list[tuple[str, Scalar]]:
    # The named volume of a long-form item.
    kind, source = attribute(item, "type"), attribute(item, SOURCE)
    if not isinstance(kind, Scalar) or kind.value != "volume":
        return []
    if not isinstance(source, Scalar) or not source.value:
        return []
    return [(source.value, source)]


def _names_in(section: str, item: Node) -> list[tuple[str, Scalar]]:
    # The names that one item of a service's section refers to.
    if section == VOLUMES:
        return _volume_names(item)
    if isinstance(item, Scalar):
        return [(item.value, item)]
    source = attribute(item, SOURCE)
    return [(source.value, source)] if isinstance(source, Scalar) else []
