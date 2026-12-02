# python-kind: library
"""The validator: checks a parsed file against the pinned schema and reports every problem (decision 002; design 4.11).

It dispatches each keyword of a schema to its class in the registry. Annotations are read and ignored. An alias is not
resolved, so it is not judged here (STRUCT-007 reports it).
"""

from __future__ import annotations

import re

from composecheck.exits import DidNotRun
from composecheck.schema import pin
from composecheck.schema.keywords.base import ANNOTATIONS
from composecheck.schema.problems import Problem, ordered
from composecheck.schema.registry import KeywordRegistry, default_registry
from composecheck.yaml.tree import Alias, Mapping


class Validator:
    def __init__(self, root: dict, registry: KeywordRegistry) -> None:
        self.root = root
        self.registry = registry

    def validate(self, node, schema, path: str = "") -> list[Problem]:
        if isinstance(node, Alias):
            return []
        problems: list[Problem] = []
        for name in schema:
            if name in ANNOTATIONS:
                continue
            problems += self.registry.get(name).check(node, schema, path, self)
        return problems

    def is_valid(self, node, schema) -> bool:
        return not self.validate(node, schema)

    def resolve(self, reference: str) -> dict:
        """A local `#/...` reference into the root schema (decision 002: nothing else is followed)."""
        if not reference.startswith("#/"):
            raise DidNotRun(f"the schema reference {reference!r} is not local")
        target = self.root
        for part in reference[2:].split("/"):
            target = target[part]
        return target

    @staticmethod
    def _declared_keys(names, schema: dict) -> set:
        """The keys named by `properties` or `patternProperties`, or all of them when `additionalProperties` is present."""
        keys = set()
        properties = schema.get("properties", {})
        patterns = schema.get("patternProperties", {})
        keys.update(name for name in names if name in properties)
        keys.update(
            name for name in names if any(re.search(p, name) for p in patterns)
        )
        if "additionalProperties" in schema:
            keys.update(names)
        return keys

    def evaluated(self, node: Mapping, schema: dict) -> set:
        """The keys of `node` that the schema evaluates: named by properties or patternProperties, taken by
        additionalProperties, or evaluated by a reference or a sub-schema that holds for the node. The keyword
        unevaluatedProperties itself is not counted here; it is the one that uses this result."""
        keys = self._declared_keys(node.keys(), schema)
        if "$ref" in schema:
            keys |= self.evaluated(node, self.resolve(schema["$ref"]))
        for sub in schema.get("allOf", []):
            keys |= self.evaluated(node, sub)
        for combinator in ("anyOf", "oneOf"):
            for sub in schema.get(combinator, []):
                if self.is_valid(node, sub):
                    keys |= self.evaluated(node, sub)
        return keys


_shared: Validator | None = None


def _validator() -> Validator:
    global _shared
    if _shared is None:
        _shared = Validator(pin.load(), default_registry())
    return _shared


def tree_problems(tree) -> list[Problem]:
    """Every place the parsed file does not match the pinned schema, in file order."""
    checker = _validator()
    return ordered(checker.validate(tree, checker.root))
