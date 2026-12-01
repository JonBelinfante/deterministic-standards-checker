# python-kind: library
"""A cache that keeps the most recently used entries."""

__all__ = ["SmallCache"]

from collections import OrderedDict
from collections.abc import Hashable


class SmallCache:
    """A cache with a fixed number of entries.

    Attributes:
        capacity: The most entries that it holds.
    """

    def __init__(self, capacity: int) -> None:
        """Make an empty cache.

        Args:
            capacity: The most entries that it holds.

        Raises:
            ValueError: The capacity is not above zero.
        """
        if capacity < 1:
            raise ValueError("the capacity must be above zero")
        self.capacity = capacity
        self._entries: OrderedDict[Hashable, object] = OrderedDict()

    def get(self, key: Hashable) -> object | None:
        """Read an entry and mark it as used.

        Args:
            key: The key of the entry.

        Returns:
            The value, or None when there is no such entry.
        """
        if key not in self._entries:
            return None
        self._entries.move_to_end(key)
        return self._entries[key]

    def put(self, key: Hashable, value: object) -> None:
        """Store an entry, and drop the least recently used one if full.

        Args:
            key: The key of the entry.
            value: The value to keep.
        """
        self._entries[key] = value
        self._entries.move_to_end(key)
        if len(self._entries) > self.capacity:
            self._entries.popitem(last=False)
