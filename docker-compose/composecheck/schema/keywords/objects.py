# python-kind: library
"""Keywords for mappings.

They are properties, patternProperties, additionalProperties, required
and unevaluatedProperties.
"""

from __future__ import annotations

__all__ = [
    "AdditionalPropertiesKeyword",
    "PatternPropertiesKeyword",
    "PropertiesKeyword",
    "RequiredKeyword",
    "UnevaluatedPropertiesKeyword",
]

from composecheck.schema.keywords.base import at, Context, Keyword, matches
from composecheck.schema.problems import child, Problem
from composecheck.yaml.tree import Mapping, Node, Scalar

PROPERTIES = "properties"
PATTERNS = "patternProperties"


def _matches_pattern(schema: dict[str, object], key: str) -> bool:
    # True when a patternProperties pattern takes the key.
    return any(matches(pattern, key) for pattern in schema.get(PATTERNS, {}))


def _judge_other(
    key: Scalar,
    value: Node,
    argument: object,
    path: str,
    ctx: Context,
) -> list[Problem]:
    # Judge a property that no other keyword takes, against the
    # argument: false, a schema, or true.
    if isinstance(argument, bool) and not argument:
        return [at(key, child(path, key.value), "is not allowed here")]
    if isinstance(argument, dict):
        return ctx.validate(value, argument, child(path, key.value))
    return []


class PropertiesKeyword(Keyword):
    """The named properties match their sub-schemas."""

    name = PROPERTIES

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge each named property.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if not isinstance(node, Mapping):
            return []
        named = schema[PROPERTIES]
        problems = []
        for key, value in node.entries:
            if key.value in named:
                problems += ctx.validate(
                    value, named[key.value], child(path, key.value)
                )
        return problems


class PatternPropertiesKeyword(Keyword):
    """The properties a pattern takes match its sub-schema."""

    name = PATTERNS

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge each property that a pattern takes.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if not isinstance(node, Mapping):
            return []
        problems = []
        for key, value in node.entries:
            for pattern, sub in schema[PATTERNS].items():
                if matches(pattern, key.value):
                    problems += ctx.validate(
                        value, sub, child(path, key.value)
                    )
        return problems


class AdditionalPropertiesKeyword(Keyword):
    """The properties that are neither named nor matched."""

    name = "additionalProperties"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge each other property.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if not isinstance(node, Mapping):
            return []
        problems = []
        for key, value in node.entries:
            named = key.value in schema.get(PROPERTIES, {})
            if not named and not _matches_pattern(schema, key.value):
                problems += _judge_other(
                    key, value, schema[self.name], path, ctx
                )
        return problems


class RequiredKeyword(Keyword):
    """The required keys are present."""

    name = "required"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Find the missing keys.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if not isinstance(node, Mapping):
            return []
        present = set(node.keys())
        return [
            at(node, path, f"is missing the required key {key}")
            for key in schema[self.name]
            if key not in present
        ]


class UnevaluatedPropertiesKeyword(Keyword):
    """The properties that no other keyword evaluates."""

    name = "unevaluatedProperties"

    def check(
        self, node: Node, schema: dict[str, object], path: str, ctx: Context
    ) -> list[Problem]:
        """Judge each property that is not evaluated.

        Args:
            node: The node.
            schema: The schema that holds the keyword.
            path: Where the node is.
            ctx: The validator.

        Returns:
            The problems.
        """
        if not isinstance(node, Mapping):
            return []
        evaluated = ctx.evaluated(node, schema)
        problems = []
        for key, value in node.entries:
            if key.value not in evaluated:
                problems += _judge_other(
                    key, value, schema[self.name], path, ctx
                )
        return problems
