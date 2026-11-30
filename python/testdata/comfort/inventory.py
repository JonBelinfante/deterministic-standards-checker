# python-kind: library
"""Keep a small stock list in memory and on disk."""

__all__ = [
    "Item",
    "Stock",
    "StockError",
    "Unit",
    "load_stock",
    "save_stock",
]

import json
import logging
import pathlib
from dataclasses import asdict, dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class Unit(Enum):
    """The unit in which an item is counted."""

    PIECE = "piece"
    KILOGRAM = "kilogram"
    LITRE = "litre"


class StockError(Exception):
    """Raised when the stock cannot be changed or read."""


@dataclass
class Item:
    """One kind of thing in stock.

    Attributes:
        name: What the item is called.
        unit: How the item is counted.
        quantity: How many units are in stock.
    """

    name: str
    unit: Unit
    quantity: int = 0


class Stock:
    """A list of items, found by name.

    Attributes:
        items: The items, by name.
    """

    def __init__(self) -> None:
        """Start with no items."""
        self.items: dict[str, Item] = {}

    def add(self, name: str, unit: Unit, quantity: int) -> Item:
        """Add stock of an item, creating the item if it is new.

        Args:
            name: The name of the item.
            unit: The unit of the item.
            quantity: How many units to add.

        Returns:
            The item, with its new quantity.

        Raises:
            StockError: The quantity is below zero, or the unit is not
                the unit of the item that is already in stock.
        """
        if quantity < 0:
            raise StockError(f"cannot add a negative quantity of {name}")
        item = self.items.get(name)
        if item is None:
            item = Item(name, unit)
            self.items[name] = item
        elif item.unit is not unit:
            raise StockError(f"{name} is counted in {item.unit.value}")
        item.quantity += quantity
        return item

    def take(self, name: str, quantity: int) -> Item:
        """Take stock of an item away.

        Args:
            name: The name of the item.
            quantity: How many units to take.

        Returns:
            The item, with its new quantity.

        Raises:
            StockError: There is no such item, or fewer units than asked.
        """
        item = self.items.get(name)
        if item is None:
            raise StockError(f"there is no {name} in stock")
        if quantity > item.quantity:
            raise StockError(f"only {item.quantity} of {name} in stock")
        item.quantity -= quantity
        return item

    def names(self) -> list[str]:
        """List the names of the items, in order.

        Returns:
            The names, sorted.
        """
        return sorted(self.items)


def save_stock(stock: Stock, path: pathlib.Path) -> None:
    """Write the stock to a JSON file.

    Args:
        stock: The stock to write.
        path: The file to write.
    """
    rows = [
        {**asdict(item), "unit": item.unit.value}
        for item in stock.items.values()
    ]
    with path.open("w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)
    logger.info("saved %d items to %s", len(rows), path)


def load_stock(path: pathlib.Path) -> Stock:
    """Read the stock from a JSON file.

    Args:
        path: The file to read.

    Returns:
        The stock that the file holds.

    Raises:
        StockError: The file cannot be read or is not valid JSON.
    """
    try:
        with path.open(encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise StockError(f"cannot read the stock from {path}") from e
    stock = Stock()
    for row in rows:
        stock.add(row["name"], Unit(row["unit"]), row["quantity"])
    return stock
