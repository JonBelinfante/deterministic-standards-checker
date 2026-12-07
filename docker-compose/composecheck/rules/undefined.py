# python-kind: library
"""Names that services use and no section defines.

They are what NETWORK-001, VOLUME-001, SECRET-001 and CONFIG-001
report. This is a helper for the rules, not a rule.
"""

from __future__ import annotations

__all__ = ["undefined_findings"]

from composecheck.definitions import DEFAULT_NETWORK, defined, references
from composecheck.rules.base import Finding
from composecheck.yaml.tree import Node

NETWORKS = "networks"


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
