# python-kind: library
"""The keyword registry: keyword name to keyword class instance.

A name not in it is refused (design 4.11, F-8). Adding a keyword is one
class and one line here; the validator does not change.
"""

from __future__ import annotations

__all__ = ["KeywordRegistry", "default_registry"]

from composecheck.schema.keywords.arrays import (
    ItemsKeyword,
    UniqueItemsKeyword,
)
from composecheck.schema.keywords.base import Keyword
from composecheck.schema.keywords.combinators import (
    AllOfKeyword,
    AnyOfKeyword,
    OneOfKeyword,
)
from composecheck.schema.keywords.objects import (
    AdditionalPropertiesKeyword,
    PatternPropertiesKeyword,
    PropertiesKeyword,
    RequiredKeyword,
    UnevaluatedPropertiesKeyword,
)
from composecheck.schema.keywords.refs import RefKeyword
from composecheck.schema.keywords.scalars import (
    EnumKeyword,
    MaximumKeyword,
    MinimumKeyword,
    PatternKeyword,
    TypeKeyword,
)

KEYWORDS = (
    TypeKeyword,
    EnumKeyword,
    PatternKeyword,
    MinimumKeyword,
    MaximumKeyword,
    PropertiesKeyword,
    PatternPropertiesKeyword,
    AdditionalPropertiesKeyword,
    RequiredKeyword,
    UnevaluatedPropertiesKeyword,
    ItemsKeyword,
    UniqueItemsKeyword,
    AllOfKeyword,
    AnyOfKeyword,
    OneOfKeyword,
    RefKeyword,
)


class KeywordRegistry:
    """The keywords by name."""

    def __init__(self) -> None:
        """Start with no keywords."""
        self._by_name: dict[str, Keyword] = {}

    def register(self, keyword: Keyword) -> None:
        """Add a keyword.

        Args:
            keyword: The keyword.

        Raises:
            ValueError: Its name is registered already.
        """
        if keyword.name in self._by_name:
            raise ValueError(f"keyword {keyword.name} is registered twice")
        self._by_name[keyword.name] = keyword

    def get(self, name: str) -> Keyword:
        """Find a keyword.

        Args:
            name: Its name.

        Returns:
            The keyword.

        Raises:
            KeyError: The keyword is not supported.
        """
        if name not in self._by_name:
            raise KeyError(f"the schema keyword {name!r} is not supported")
        return self._by_name[name]

    def names(self) -> list[str]:
        """List the keywords.

        Returns:
            Their names, sorted.
        """
        return sorted(self._by_name)


def default_registry() -> KeywordRegistry:
    """Make a registry of every supported keyword.

    Returns:
        The registry.
    """
    registry = KeywordRegistry()
    for keyword in KEYWORDS:
        registry.register(keyword())
    return registry
