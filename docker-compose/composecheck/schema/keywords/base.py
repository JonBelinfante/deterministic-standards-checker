# python-kind: library
"""The keyword interface (design 4.11, F-8).

A keyword judges one node against the schema that holds it and returns
the problems it finds. The validator is not edited when a keyword is
added.
"""

from __future__ import annotations

__all__ = ["ANNOTATIONS", "Context", "Keyword", "at", "matches"]

from abc import ABC, abstractmethod
import re
from typing import Protocol

from composecheck.schema.problems import Problem
from composecheck.yaml.tree import Mapping, Node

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


class Context(Protocol):
    """What a keyword asks of the validator."""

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

    def is_valid(self, node: Node, schema: dict[str, object]) -> bool:
        """Say whether a node matches a schema.

        Args:
            node: The node.
            schema: The schema.

        Returns:
            True when there is no problem.
        """

    def resolve(self, reference: str) -> dict[str, object]:
        """Follow a local reference.

        Args:
            reference: The reference.

        Returns:
            The schema it names.
        """

    def evaluated(self, node: Mapping, schema: dict[str, object]) -> set[str]:
        """Give the keys of a mapping that a schema evaluates.

        Args:
            node: The mapping.
            schema: The schema.

        Returns:
            The keys.
        """


class Keyword(ABC):
    """One keyword of the schema.

    Set `name` to the keyword and write `check`.
    """

    name = ""

    @abstractmethod
    def check(
        self,
        node: Node,
        schema: dict[str, object],
        path: str,
        ctx: Context,
    ) -> list[Problem]:
        """Judge a node.

        Args:
            node: The node.
            schema: The schema object that holds this keyword; its
                argument is schema[self.name].
            path: Where the node is.
            ctx: The validator, which validates sub-schemas, resolves
                references and works out evaluated properties.

        Returns:
            The problems.
        """

    def __repr__(self) -> str:
        """Name the keyword.

        Returns:
            The class and the keyword.
        """
        return f"<{type(self).__name__} {self.name}>"


def at(node: Node, path: str, message: str) -> Problem:
    """Make a problem at a node's own line and column.

    Args:
        node: The node.
        path: Where it is.
        message: What is wrong.

    Returns:
        The problem.
    """
    return Problem(path, message, node.line, node.column)


def matches(pattern: str, text: str) -> bool:
    """Say whether a pattern of the schema is found in a text.

    The patterns come from the pinned schema, so they are compiled when
    it is read.

    Args:
        pattern: The pattern.
        text: The text.

    Returns:
        True when it is found.
    """
    return re.search(pattern, text) is not None
