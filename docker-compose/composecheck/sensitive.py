# python-kind: library
"""Sensitive names, and the secrets a service mounts (F-1, design 4.4). A shared fact: it answers questions about names
and paths and judges nothing. The name is only how the checker decides a variable is sensitive (SECRET-005)."""

from __future__ import annotations

import re

from composecheck.definitions import attribute
from composecheck.standard import PATH_PARTS, SECRETS_DIR, SENSITIVE_WORDS
from composecheck.yaml.tree import Mapping, Scalar, Sequence

_SPLIT = re.compile(r"[_.\-]")


def name_parts(name: str) -> list[str]:
    """The parts of a name, split at `_`, `.` and `-`, in capitals."""
    return _SPLIT.split(name.upper())


def is_sensitive(name: str) -> bool:
    """True when a sensitive word (PASSWORD, KEY, ...) is one of the name's parts. `KEYCLOAK_URL` is not."""
    return any(part in SENSITIVE_WORDS for part in name_parts(name))


def names_a_location(name: str) -> bool:
    """True when the name's last part is FILE, PATH or DIR: the value is where something is, not the secret."""
    return name_parts(name)[-1] in PATH_PARTS


def mounted_paths(service) -> set[str]:
    """The paths under /run/secrets/ that a service's `secrets:` list mounts.

    Short form `NAME` mounts /run/secrets/NAME. Long form mounts `target` (under /run/secrets/ unless it starts
    with `/`), or, with no target, `source`.
    """
    mounted = set()
    items = attribute(service, "secrets")
    if not isinstance(items, Sequence):
        return mounted
    for item in items.items:
        if isinstance(item, Scalar):
            mounted.add(SECRETS_DIR + item.value)
        elif isinstance(item, Mapping):
            source, target = attribute(
                item, "source"
            ), attribute(item, "target")
            if isinstance(target, Scalar):
                mounted.add(
                    target.value
                    if target.value.startswith("/")
                    else SECRETS_DIR + target.value
                )
            elif isinstance(source, Scalar):
                mounted.add(SECRETS_DIR + source.value)
    return mounted


def words_of(node):
    """The words a service passes to a program in `node` (command, entrypoint or healthcheck test): each with the
    scalar node it was written in. A list item is split at spaces too, so `CMD-SHELL` strings are read."""
    if isinstance(node, Scalar):
        return [(word, node) for word in node.value.split()]
    if isinstance(node, Sequence):
        return [
            (word, item) for item in node.items
            if isinstance(item, Scalar) for word in item.value.split()
        ]
    return []
