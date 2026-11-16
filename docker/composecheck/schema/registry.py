"""The keyword registry: keyword name to keyword class instance. A name not in it is refused (design 4.11, F-8).
Adding a keyword is one class and one line here; the validator does not change."""
from typing import Dict, List

from .keywords.arrays import ItemsKeyword, UniqueItemsKeyword
from .keywords.base import Keyword
from .keywords.combinators import AllOfKeyword, AnyOfKeyword, OneOfKeyword
from .keywords.objects import (
    AdditionalPropertiesKeyword,
    PatternPropertiesKeyword,
    PropertiesKeyword,
    RequiredKeyword,
    UnevaluatedPropertiesKeyword,
)
from .keywords.refs import RefKeyword
from .keywords.scalars import EnumKeyword, MaximumKeyword, MinimumKeyword, PatternKeyword, TypeKeyword


class KeywordRegistry:
    def __init__(self) -> None:
        self._by_name: Dict[str, Keyword] = {}

    def register(self, keyword: Keyword) -> None:
        if keyword.name in self._by_name:
            raise ValueError(f"keyword {keyword.name} is registered twice")
        self._by_name[keyword.name] = keyword

    def get(self, name: str) -> Keyword:
        if name not in self._by_name:
            raise KeyError(f"the schema keyword {name!r} is not supported")
        return self._by_name[name]

    def names(self) -> List[str]:
        return sorted(self._by_name)


def default_registry() -> KeywordRegistry:
    registry = KeywordRegistry()
    for keyword in (
        TypeKeyword(), EnumKeyword(), PatternKeyword(), MinimumKeyword(), MaximumKeyword(),
        PropertiesKeyword(), PatternPropertiesKeyword(), AdditionalPropertiesKeyword(), RequiredKeyword(),
        UnevaluatedPropertiesKeyword(), ItemsKeyword(), UniqueItemsKeyword(),
        AllOfKeyword(), AnyOfKeyword(), OneOfKeyword(), RefKeyword(),
    ):
        registry.register(keyword)
    return registry
