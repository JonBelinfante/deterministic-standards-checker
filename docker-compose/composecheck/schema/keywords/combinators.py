# python-kind: library
"""Keywords that combine sub-schemas: allOf, anyOf and oneOf."""

from __future__ import annotations

__all__ = ["AllOfKeyword", "AnyOfKeyword", "OneOfKeyword"]

from composecheck.schema.keywords.base import at, Context, Keyword
from composecheck.schema.problems import Problem
from composecheck.schema.values import is_bare
from composecheck.yaml.tree import Node

NONE_MATCH = "matches none of the allowed forms"


class AllOfKeyword(Keyword):
    """A node matches every sub-schema."""

    name = "allOf"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge the node against each sub-schema.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        problems = []
        for sub in schema[self.name]:
            problems += ctx.validate(node, sub, path)
        return problems


class AnyOfKeyword(Keyword):
    """A node matches at least one sub-schema."""

    name = "anyOf"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Require one match.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if is_bare(node):
            return []
        if any(ctx.is_valid(node, sub) for sub in schema[self.name]):
            return []
        return [at(node, path, NONE_MATCH)]


class OneOfKeyword(Keyword):
    """A node matches exactly one sub-schema."""

    name = "oneOf"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Require exactly one match.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        count = sum(1 for sub in schema[self.name] if ctx.is_valid(node, sub))
        if count == 1 or (count > 1 and is_bare(node)):
            return []
        if not count:
            return [at(node, path, NONE_MATCH)]
        return [at(node, path, "matches more than one of the allowed forms")]
