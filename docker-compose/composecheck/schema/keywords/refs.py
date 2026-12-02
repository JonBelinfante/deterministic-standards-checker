# python-kind: library
"""The $ref keyword: a local reference, `#/...` only (decision 002)."""

from __future__ import annotations

__all__ = ["RefKeyword"]

from composecheck.schema.keywords.base import Context, Keyword
from composecheck.schema.problems import Problem
from composecheck.yaml.tree import Node


class RefKeyword(Keyword):
    """A node matches the schema that a reference names."""

    name = "$ref"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge the node against the named schema.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        return ctx.validate(node, ctx.resolve(schema[self.name]), path)
