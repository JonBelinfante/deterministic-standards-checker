# python-kind: library
"""The $ref keyword: a local reference into the same schema, `#/...` only (decision 002)."""

from __future__ import annotations

from composecheck.schema.keywords.base import Keyword
from composecheck.schema.problems import Problem


class RefKeyword(Keyword):
    name = "$ref"

    def check(self, node, schema, path, ctx) -> list[Problem]:
        return ctx.validate(node, ctx.resolve(schema["$ref"]), path)
