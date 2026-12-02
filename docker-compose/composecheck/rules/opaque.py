# python-kind: library
"""Values the checker cannot see (STRUCT-007): a section that is an alias, or a mapping with a merge key. The checker never
resolves them, so a rule that judges the section reports that it cannot, instead of passing silently. A helper for the
rules, not a rule."""

from __future__ import annotations

from composecheck.definitions import attribute
from composecheck.rules.base import Finding
from composecheck.yaml.tree import Alias, Mapping


def opaque_findings(service, section: str):
    """One finding if `section` of the service is an alias, or has a merge key."""
    node = attribute(service, section)
    if isinstance(node, Alias):
        return [
            Finding(
                node.line,
                node.column,
                f"`{section}:` is an alias; write its values out so they can "
                "be judged"
            )
        ]
    if isinstance(node, Mapping):
        return [
            Finding(
                key.line,
                key.column,
                "the merge key `<<` hides values from the checker; write them "
                "out"
            )
                for key, _ in node.entries if key.value == "<<"]
    return []
