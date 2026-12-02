# python-kind: library
"""Keywords that combine sub-schemas: allOf, anyOf and oneOf."""

from __future__ import annotations

from composecheck.schema.keywords.base import Keyword, at
from composecheck.schema.problems import Problem
from composecheck.schema.values import is_bare


class AllOfKeyword(Keyword):
    name = "allOf"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        problems = []
        for sub in schema["allOf"]:
            problems += ctx.validate(node, sub, path)
        return problems


class AnyOfKeyword(Keyword):
    name = "anyOf"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        if is_bare(node) or any(
            ctx.is_valid(node, sub) for sub in schema["anyOf"]
        ):
            return []
        return [at(node, path, "matches none of the allowed forms")]


class OneOfKeyword(Keyword):
    name = "oneOf"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        matches = sum(1 for sub in schema["oneOf"] if ctx.is_valid(node, sub))
        if matches == 1 or (matches > 1 and is_bare(node)):
            return []
        if matches == 0:
            return [at(node, path, "matches none of the allowed forms")]
        return [at(node, path, "matches more than one of the allowed forms")]
