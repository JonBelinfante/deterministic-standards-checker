# python-kind: library
"""Keywords for the type and value of a node.

They are type, enum, pattern, minimum and maximum.
"""

from __future__ import annotations

__all__ = [
    "EnumKeyword",
    "MaximumKeyword",
    "MinimumKeyword",
    "PatternKeyword",
    "TypeKeyword",
]

from collections.abc import Iterable
from decimal import Decimal

from composecheck.schema.keywords.base import at, Context, Keyword, matches
from composecheck.schema.problems import Problem
from composecheck.schema.values import is_bare, to_python, type_of
from composecheck.yaml.tree import Alias, Node

ACCEPTS_BARE = {"string", "number", "integer", "boolean"}
INTEGER = "integer"
NUMBER = "number"


def _names(types: Iterable[str]) -> str:
    # The types in words, such as "a string or an object".
    return " or ".join(
        ("an " if name[0] in "aeiou" else "a ") + name for name in types
    )


def _is_unknown(node: Node) -> bool:
    # True for a node whose value cannot be known.
    return isinstance(node, Alias) or is_bare(node)


class TypeKeyword(Keyword):
    """A node has one of the allowed types."""

    name = "type"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Compare the type of the node.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        wanted = schema[self.name]
        expected = [wanted] if isinstance(wanted, str) else list(wanted)
        actual, _ = type_of(node)
        if actual in expected or (actual == INTEGER and NUMBER in expected):
            return []
        if is_bare(node) and ACCEPTS_BARE.intersection(expected):
            return []
        return [at(node, path, f"expected {_names(expected)}, found {actual}")]


class EnumKeyword(Keyword):
    """A node has one of the listed values."""

    name = "enum"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Compare the value of the node.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if _is_unknown(node):
            return []
        value = to_python(node)
        options = schema[self.name]
        if any(
            type(value) is type(option) and value == option
            for option in options
        ):
            return []
        allowed = ", ".join(str(option) for option in options)
        return [at(node, path, f"must be one of {allowed}")]


class PatternKeyword(Keyword):
    """A string matches the pattern."""

    name = "pattern"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Search the string for the pattern.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if _is_unknown(node):
            return []
        actual, value = type_of(node)
        pattern = schema[self.name]
        if actual != "string" or matches(pattern, value):
            return []
        return [at(node, path, f"does not match the pattern {pattern}")]


def _numeric(node: Node) -> int | Decimal | None:
    # The value of a number whose value is known.
    if _is_unknown(node):
        return None
    actual, value = type_of(node)
    return value if actual in (INTEGER, NUMBER) else None


class MinimumKeyword(Keyword):
    """A number is not below the minimum."""

    name = "minimum"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Compare the number.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        value = _numeric(node)
        if value is None or value >= schema[self.name]:
            return []
        return [at(node, path, f"must be at least {schema[self.name]}")]


class MaximumKeyword(Keyword):
    """A number is not above the maximum."""

    name = "maximum"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Compare the number.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        value = _numeric(node)
        if value is None or value <= schema[self.name]:
            return []
        return [at(node, path, f"must be at most {schema[self.name]}")]
