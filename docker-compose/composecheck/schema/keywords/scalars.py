# python-kind: library
"""Keywords for the type and value of a node: type, enum, pattern, minimum and maximum."""

from __future__ import annotations

import re

from composecheck.schema.keywords.base import Keyword, at
from composecheck.schema.problems import Problem
from composecheck.schema.values import is_bare, to_python, type_of
from composecheck.yaml.tree import Alias

ACCEPTS_BARE = {"string", "number", "integer", "boolean"}


def _names(types) -> str:
    return " or ".join(
        ("an " if name[0] in "aeiou" else "a ") + name for name in types
    )


class TypeKeyword(Keyword):
    name = "type"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        expected = schema["type"]
        expected = [expected] if isinstance(expected, str) else list(expected)
        actual, _ = type_of(node)
        if actual in expected or (
            actual == "integer" and "number" in expected
        ):
            return []
        if is_bare(node) and ACCEPTS_BARE.intersection(expected):
            return []
        return [at(node, path, f"expected {_names(expected)}, found {actual}")]


class EnumKeyword(Keyword):
    name = "enum"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if isinstance(node, Alias) or is_bare(node):
            return []
        value = to_python(node)
        options = schema["enum"]
        if any(
            type(value) is type(option)
            and value == option for option in options
        ):
            return []
        allowed = ", ".join(str(option) for option in options)
        return [at(node, path, f"must be one of {allowed}")]


class PatternKeyword(Keyword):
    name = "pattern"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if isinstance(node, Alias) or is_bare(node):
            return []
        actual, value = type_of(node)
        if actual != "string" or re.search(schema["pattern"], value):
            return []
        return [
            at(node, path, f"does not match the pattern {schema['pattern']}")
        ]


class _Bound(Keyword):
    def _numeric(self, node):
        if isinstance(node, Alias) or is_bare(node):
            return None
        actual, value = type_of(node)
        if actual in ("integer", "number"):
            return value
        return None


class MinimumKeyword(_Bound):
    name = "minimum"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        value = self._numeric(node)
        if value is None or value >= schema["minimum"]:
            return []
        return [at(node, path, f"must be at least {schema['minimum']}")]


class MaximumKeyword(_Bound):
    name = "maximum"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        value = self._numeric(node)
        if value is None or value <= schema["maximum"]:
            return []
        return [at(node, path, f"must be at most {schema['maximum']}")]
