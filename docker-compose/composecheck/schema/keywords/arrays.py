# python-kind: library
"""Keywords for sequences: items and uniqueItems."""

from __future__ import annotations

__all__ = ["ItemsKeyword", "UniqueItemsKeyword"]

import json

from composecheck.schema.keywords.base import at, Context, Keyword
from composecheck.schema.problems import child, Problem
from composecheck.schema.values import to_python
from composecheck.yaml.tree import Alias, Node, Sequence


class ItemsKeyword(Keyword):
    """Each item of a sequence matches a sub-schema."""

    name = "items"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge each item.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if not isinstance(node, Sequence):
            return []
        problems = []
        for index, item in enumerate(node.items):
            problems += ctx.validate(
                item, schema[self.name], child(path, str(index))
            )
        return problems


class UniqueItemsKeyword(Keyword):
    """No item of a sequence repeats an earlier one."""

    name = "uniqueItems"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Find the repeats.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        wanted = schema[self.name]
        enabled = isinstance(wanted, bool) and wanted
        if not isinstance(node, Sequence) or not enabled:
            return []
        seen = set()
        problems = []
        for index, item in enumerate(node.items):
            if isinstance(item, Alias):
                continue
            # The JSON text keeps 1, 1.0 and "1" apart.
            key = json.dumps(to_python(item), sort_keys=True, default=str)
            if key in seen:
                problems.append(
                    at(
                        item,
                        child(path, str(index)),
                        "duplicates an earlier item",
                    )
                )
            seen.add(key)
        return problems
