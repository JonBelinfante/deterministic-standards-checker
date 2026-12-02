# python-kind: library
"""Sensitive names, and the secrets a service mounts (F-1, design 4.4).

This is a shared fact: it answers questions about names and paths and
judges nothing. The name is only how the checker decides that a variable
is sensitive (SECRET-005).
"""

from __future__ import annotations

__all__ = [
    "is_sensitive",
    "mounted_paths",
    "name_parts",
    "names_a_location",
    "words_of",
]

import re

from composecheck.definitions import attribute
from composecheck.standard import PATH_PARTS, SECRETS_DIR, SENSITIVE_WORDS
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence

_SPLIT = re.compile(r"[_.\-]")


def name_parts(name: str) -> list[str]:
    """Split a name at `_`, `.` and `-`.

    Args:
        name: The name.

    Returns:
        The parts, in capitals.
    """
    return _SPLIT.split(name.upper())


def is_sensitive(name: str) -> bool:
    """Say whether a sensitive word is one of the parts of a name.

    `PASSWORD` and `KEY` are such words; `KEYCLOAK_URL` has neither.

    Args:
        name: The name.

    Returns:
        True when the name is sensitive.
    """
    return any(part in SENSITIVE_WORDS for part in name_parts(name))


def names_a_location(name: str) -> bool:
    """Say whether a name says where something is, not what it is.

    Args:
        name: The name.

    Returns:
        True when the last part is FILE, PATH or DIR.
    """
    return name_parts(name)[-1] in PATH_PARTS


def mounted_paths(service: Node) -> set[str]:
    """Find the paths under /run/secrets/ that a service mounts.

    The short form `NAME` mounts /run/secrets/NAME. The long form mounts
    `target` (under /run/secrets/ unless it starts with `/`), or, with
    no target, `source`.

    Args:
        service: The service.

    Returns:
        The paths.
    """
    items = attribute(service, "secrets")
    if not isinstance(items, Sequence):
        return set()
    paths = (_mounted_path(item) for item in items.items)
    return {path for path in paths if path is not None}


def _mounted_path(item: Node) -> str | None:
    # The path that one item of `secrets:` mounts, if it names one.
    if isinstance(item, Scalar):
        return SECRETS_DIR + item.value
    if not isinstance(item, Mapping):
        return None
    target = attribute(item, "target")
    if isinstance(target, Scalar):
        return _target_path(target.value)
    source = attribute(item, "source")
    return SECRETS_DIR + source.value if isinstance(source, Scalar) else None


def _target_path(target: str) -> str:
    # A target is under /run/secrets/ unless it is absolute.
    return target if target.startswith("/") else SECRETS_DIR + target


def words_of(node: Node | None) -> list[tuple[str, Scalar]]:
    """Find the words a service passes to a program.

    The node is a command, an entrypoint or a healthcheck test. A list
    item is split at spaces too, so `CMD-SHELL` strings are read.

    Args:
        node: The node.

    Returns:
        Each word with the scalar node it was written in.
    """
    if isinstance(node, Scalar):
        return [(word, node) for word in node.value.split()]
    if not isinstance(node, Sequence):
        return []
    found = []
    for item in node.items:
        if isinstance(item, Scalar):
            found += words_of(item)
    return found
