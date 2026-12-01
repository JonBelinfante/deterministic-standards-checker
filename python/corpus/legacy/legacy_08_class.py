# python-kind: library
"""A stack."""

__all__ = ["Stack"]


class Stack:
    """A stack."""

    items = []

    def push(self, item):
        """Push an item."""
        self.items.append(item)

    def pop(self):
        """Pop an item."""
        if len(self.items) == 0:
            raise Exception("empty")
        return self.items.pop()
