# python-kind: library
"""A dataclass with a list field."""

__all__ = ["Basket"]

from dataclasses import dataclass, field


@dataclass
class Basket:
    """A basket of items.

    Attributes:
        items: The items.
    """

    items: list[str] = field(default_factory=list)
