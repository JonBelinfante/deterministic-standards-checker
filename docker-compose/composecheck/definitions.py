# python-kind: library
"""Top-level definitions and the names services refer to (F-6; design 4.4): networks, volumes, secrets and configs.
A shared fact. It reads the tree and judges nothing."""

from __future__ import annotations

from composecheck.services import service_entries
from composecheck.yaml.tree import Mapping, Scalar, Sequence

SECTIONS = ("networks", "volumes", "secrets", "configs")
PATH_STARTS = ("/", "~", ".")
# Compose always provides it; it need not be defined
DEFAULT_NETWORK = "default"


def attribute(node, name: str):
    return node.get(name) if isinstance(node, Mapping) else None


def key_node(node, name: str) -> Scalar | None:
    if isinstance(node, Mapping):
        for key, _ in node.entries:
            if key.value == name:
                return key
    return None


def defined(tree, section: str) -> dict[str, tuple[Scalar, object]]:
    """The top-level entries of `section`: name to (key, value). Empty when there are none."""
    if not isinstance(tree, Mapping):
        return {}
    value = tree.get(section)
    if not isinstance(value, Mapping):
        return {}
    return {key.value: (key, node) for key, node in value.entries}


def is_external(node) -> bool:
    value = attribute(node, "external")
    return isinstance(value, Scalar) and value.value == "true"


def is_path(text: str) -> bool:
    return text.startswith(PATH_STARTS)


def labels(node) -> list[tuple[str, Scalar]]:
    """The label names of a top-level definition, in map or list form, each with the node where it is written."""
    value = attribute(node, "labels")
    if isinstance(value, Mapping):
        return [(key.value, key) for key, _ in value.entries]
    if isinstance(value, Sequence):
        return [
            (item.value.split("=", 1)[0], item) for item in value.items
            if isinstance(item, Scalar)
        ]
    return []


def references(tree, section: str) -> list[tuple[str, object]]:
    """The names each service refers to in `section`, with the node where each is written.

    Short and long syntax. An anonymous volume and a bind mount are not names; a volume of type volume is.
    """
    found = []
    for _, service in service_entries(tree):
        items = attribute(service, section)
        if isinstance(items, Mapping):
            if section == "networks":
                found += [(key.value, key) for key, _ in items.entries]
            continue
        if not isinstance(items, Sequence):
            continue
        for item in items.items:
            found += _names_in(section, item)
    return found


def _volume_names(item) -> list[tuple[str, object]]:
    """The named volume a `volumes:` item mounts: `name:/path` in the short form, `type: volume` in the long form."""
    if isinstance(item, Scalar):
        if ":" not in item.value:
            return []
        source = item.value.split(":", 1)[0]
        return [] if not source or is_path(source) else [(source, item)]
    return _long_volume_name(item)


def _long_volume_name(item) -> list[tuple[str, object]]:
    kind, source = attribute(item, "type"), attribute(item, "source")
    named = isinstance(kind, Scalar) and kind.value == "volume" and isinstance(
        source, Scalar
    ) and source.value
    return [(source.value, source)] if named else []


def _names_in(section: str, item) -> list[tuple[str, object]]:
    if section == "volumes":
        return _volume_names(item)
    if isinstance(item, Scalar):
        return [(item.value, item)]
    source = attribute(item, "source")
    return [(source.value, source)] if isinstance(source, Scalar) else []
