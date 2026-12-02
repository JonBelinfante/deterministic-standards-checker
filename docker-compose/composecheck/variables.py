# python-kind: library
"""The environment of a service (F-1, design 4.4): its variables, whichever form they are written in. A shared fact."""

from __future__ import annotations

from composecheck.definitions import attribute
from composecheck.yaml.tree import Mapping, Scalar, Sequence


def environment_entries(service):
    """The environment of a service, in either form: (name, value text or None when no value, node where it is written).
    A non-scalar value gives the empty text, which is a literal."""
    env = attribute(service, "environment")
    if isinstance(env, Mapping):
        return [_mapping_entry(key, value) for key, value in env.entries]
    if isinstance(env, Sequence):
        return [
            _list_entry(item) for item in env.items if isinstance(item, Scalar)
        ]
    return []


def _mapping_entry(key, value) -> tuple:
    if isinstance(value, Scalar) and value.style == "empty":
        return key.value, None, key
    if isinstance(value, Scalar):
        return key.value, value.value, value
    return key.value, "", value


def _list_entry(item) -> tuple:
    name, separator, value = item.value.partition("=")
    return name, value if separator else None, item
