"""The $ref keyword: a local reference into the same schema, `#/...` only (decision 002)."""
from typing import List

from ..keywords.base import Keyword
from ..problems import Problem


class RefKeyword(Keyword):
    name = "$ref"

    def check(self, node, schema, path, ctx) -> List[Problem]:
        return ctx.validate(node, ctx.resolve(schema["$ref"]), path)
