# python-kind: library
"""Values the checker cannot see (STRUCT-007).

They are a section that is an alias, or a mapping with a merge key. The
checker never resolves them, so a rule that judges the section reports
that it cannot, instead of passing silently. This is a helper for the
rules, not a rule.
"""

from __future__ import annotations

__all__ = ["opaque_findings"]

from composecheck.definitions import attribute
from composecheck.rules.base import Finding
from composecheck.yaml.tree import Alias, Mapping, Node


def opaque_findings(service: Node, section: str) -> list[Finding]:
    """Report a section that cannot be judged.

    Args:
        service: The node that holds the section.
        section: The name of the section.

    Returns:
        One finding if the section is an alias, one for each merge key.
    """
    node = attribute(service, section)
    if isinstance(node, Alias):
        return [
            Finding(
                node.line,
                node.column,
                f"`{section}:` is an alias; write its values out so they can "
                "be judged",
            )
        ]
    if isinstance(node, Mapping):
        return [
            Finding(
                key.line,
                key.column,
                "the merge key `<<` hides values from the checker; write "
                "them out",
            )
            for key, _ in node.entries
            if key.value == "<<"
        ]
    return []
