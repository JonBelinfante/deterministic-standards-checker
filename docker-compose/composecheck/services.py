# python-kind: library
"""The services of a file (F-5; design 4.4).

They are the entries of the top-level `services:` mapping whose value is
a mapping. Only this module and the rules that need services read them.
"""

from __future__ import annotations

__all__ = ["service_entries"]

from composecheck.yaml.tree import Mapping, Node, Scalar


def service_entries(tree: Node | None) -> list[tuple[Scalar, Mapping]]:
    """Find the services of a file.

    Args:
        tree: The parsed file.

    Returns:
        The name and the mapping of each service, in file order.
    """
    if not isinstance(tree, Mapping):
        return []
    services = tree.get("services")
    if not isinstance(services, Mapping):
        return []
    return [
        entry for entry in services.entries if isinstance(entry[1], Mapping)
    ]
