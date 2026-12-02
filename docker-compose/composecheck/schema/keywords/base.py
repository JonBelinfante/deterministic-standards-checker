# python-kind: library
"""The keyword interface (design 4.11, F-8). A keyword judges one node against the schema that holds it and returns
the problems it finds. The validator is not edited when a keyword is added."""

from __future__ import annotations

from composecheck.schema.problems import Problem

# Keywords that describe a schema and judge nothing: they are read and
# ignored.
ANNOTATIONS = frozenset({
    "$schema",
    "$id",
    "$defs",
    "$comment",
    "title",
    "description",
    "default",
    "deprecated",
    "examples",
})


class Keyword:
    name = ""

    def check(self, node, schema: dict, path: str, ctx) -> list[Problem]:
        """`schema` is the schema object that holds this keyword; its argument is schema[self.name]. `ctx` is the
        validator, which validates sub-schemas, resolves references and works out evaluated properties."""
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.name}>"


def at(node, path: str, message: str) -> Problem:
    """A problem at a node's own line and column."""
    return Problem(path, message, node.line, node.column)
