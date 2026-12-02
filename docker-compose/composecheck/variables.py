# python-kind: library
"""The environment of a service (F-1, design 4.4).

It gives the variables, whichever form they are written in. This is a
shared fact.
"""

from __future__ import annotations

__all__ = ["Variable", "environment_entries"]

from typing import NamedTuple

from composecheck.definitions import attribute
from composecheck.yaml.tree import Mapping, Node, Scalar, Sequence


class Variable(NamedTuple):
    """One variable of an environment.

    Attributes:
        name: Its name.
        value: Its value text, or None when no value is written. A value
            that is not a scalar gives the empty text, a literal.
        node: The node where it is written.
    """

    name: str
    value: str | None
    node: Node


def environment_entries(service: Node) -> list[Variable]:
    """Read the environment of a service, in either form.

    Args:
        service: The service.

    Returns:
        The variables, in file order.
    """
    env = attribute(service, "environment")
    if isinstance(env, Mapping):
        return [_mapping_entry(key, value) for key, value in env.entries]
    if isinstance(env, Sequence):
        return [
            _list_entry(item) for item in env.items if isinstance(item, Scalar)
        ]
    return []


def _mapping_entry(key: Scalar, value: Node) -> Variable:
    # The variable of one `name: value` entry.
    if isinstance(value, Scalar) and value.style == "empty":
        return Variable(key.value, None, key)
    if isinstance(value, Scalar):
        return Variable(key.value, value.value, value)
    return Variable(key.value, "", value)


def _list_entry(item: Scalar) -> Variable:
    # The variable of one `NAME=value` item.
    name, separator, value = item.value.partition("=")
    return Variable(name, value if separator else None, item)
