# python-kind: library
"""A table of handlers, found by the name of a command."""

__all__ = ["Handlers"]

from collections.abc import Callable


class Handlers:
    """The handlers of a set of commands."""

    def __init__(self) -> None:
        """Make an empty table."""
        self._table: dict[str, Callable[[str], str]] = {}

    def register(self, name: str, handler: Callable[[str], str]) -> None:
        """Add a handler.

        Args:
            name: The name of the command.
            handler: The function that runs it.

        Raises:
            ValueError: The name is already taken.
        """
        if name in self._table:
            raise ValueError(f"{name} is already registered")
        self._table[name] = handler

    def run(self, name: str, argument: str) -> str:
        """Run the handler of a command.

        Args:
            name: The name of the command.
            argument: The text to give the handler.

        Returns:
            What the handler gave.

        Raises:
            KeyError: There is no such command.
        """
        return self._table[name](argument)
