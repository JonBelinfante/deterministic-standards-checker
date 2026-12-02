# python-kind: library
"""The validator: it checks a parsed file against the pinned schema.

It reports every problem (decision 002; design 4.11). It dispatches each
keyword of a schema to its class in the registry. Annotations are read
and ignored. An alias is not resolved, so it is not judged here
(STRUCT-007 reports it).
"""

from __future__ import annotations

__all__ = ["Validator", "tree_problems"]

from collections.abc import Iterable
import functools

from composecheck.exits import DidNotRunError
from composecheck.schema import pin
from composecheck.schema.keywords.base import ANNOTATIONS, matches
from composecheck.schema.problems import ordered, Problem
from composecheck.schema.registry import default_registry, KeywordRegistry
from composecheck.yaml.tree import Alias, Mapping, Node

LOCAL = "#/"


class Validator:
    """Judges nodes against a schema.

    Attributes:
        root: The whole schema.
        registry: The keywords.
    """

    def __init__(
        self, root: dict[str, object], registry: KeywordRegistry
    ) -> None:
        """Keep the schema and the keywords.

        Args:
            root: The whole schema.
            registry: The keywords.
        """
        self.root = root
        self.registry = registry

    def validate(
        self, node: Node, schema: dict[str, object], path: str = ""
    ) -> list[Problem]:
        """Judge a node against a schema.

        Args:
            node: The node.
            schema: The schema.
            path: Where the node is.

        Returns:
            The problems.
        """
        if isinstance(node, Alias):
            return []
        problems: list[Problem] = []
        for name in schema:
            if name not in ANNOTATIONS:
                keyword = self.registry.get(name)
                problems += keyword.check(node, schema, path, self)
        return problems

    def is_valid(self, node: Node, schema: dict[str, object]) -> bool:
        """Say whether a node matches a schema.

        Args:
            node: The node.
            schema: The schema.

        Returns:
            True when there is no problem.
        """
        return not self.validate(node, schema)

    def resolve(self, reference: str) -> dict[str, object]:
        """Follow a local `#/...` reference into the root schema.

        Nothing else is followed (decision 002).

        Args:
            reference: The reference.

        Returns:
            The schema it names.

        Raises:
            DidNotRunError: The reference is not local.
        """
        if not reference.startswith(LOCAL):
            raise DidNotRunError(
                f"the schema reference {reference!r} is not local"
            )
        target = self.root
        for part in reference[len(LOCAL):].split("/"):
            target = target[part]
        return target

    def evaluated(self, node: Mapping, schema: dict[str, object]) -> set[str]:
        """Give the keys of a mapping that a schema evaluates.

        They are those named by properties or patternProperties,
        taken by additionalProperties, or evaluated by a reference or a
        sub-schema that holds for the node. The keyword
        unevaluatedProperties itself is not counted here; it is the one
        that uses this result.

        Args:
            node: The mapping.
            schema: The schema.

        Returns:
            The keys.
        """
        keys = _declared_keys(node.keys(), schema)
        if "$ref" in schema:
            keys |= self.evaluated(node, self.resolve(schema["$ref"]))
        for sub in schema.get("allOf", []):
            keys |= self.evaluated(node, sub)
        for combinator in ("anyOf", "oneOf"):
            for sub in schema.get(combinator, []):
                if self.is_valid(node, sub):
                    keys |= self.evaluated(node, sub)
        return keys


def _declared_keys(
    names: Iterable[str], schema: dict[str, object]
) -> set[str]:
    # The keys named by `properties` or `patternProperties`, or all of
    # them when `additionalProperties` is present.
    if "additionalProperties" in schema:
        return set(names)
    properties = schema.get("properties", {})
    patterns = schema.get("patternProperties", {})
    return {
        name for name in names
        if name in properties
        or any(matches(pattern, name) for pattern in patterns)
    }


@functools.lru_cache(maxsize=None)
def _validator() -> Validator:
    # The validator of the packaged schema, made once.
    return Validator(pin.load(), default_registry())


def tree_problems(tree: Node) -> list[Problem]:
    """Find every place a parsed file does not match the pinned schema.

    Args:
        tree: The parsed file.

    Returns:
        The problems, in file order.
    """
    checker = _validator()
    return ordered(checker.validate(tree, checker.root))
