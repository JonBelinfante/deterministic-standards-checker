# python-kind: library
"""The services of a file (F-5; design 4.4): the entries of the top-level `services:` mapping whose value is a mapping.
Only this module and the rules that need services read them."""

from __future__ import annotations

from composecheck.yaml.tree import Mapping, Scalar


def service_entries(tree) -> list[tuple[Scalar, Mapping]]:
    if not isinstance(tree, Mapping):
        return []
    services = tree.get("services")
    if not isinstance(services, Mapping):
        return []
    return [
        (key, value) for key,
        value in services.entries if isinstance(value, Mapping)
    ]
