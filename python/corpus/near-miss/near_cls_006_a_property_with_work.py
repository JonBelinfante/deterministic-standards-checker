# python-kind: library
"""A property that does some work."""

__all__ = ["Rectangle"]

class Rectangle:
    """A rectangle.

    Attributes:
        width: The width.
        height: The height.
    """

    def __init__(self, width: float, height: float) -> None:
        """Make a rectangle.

        Args:
            width: The width.
            height: The height.
        """
        self.width = width
        self.height = height

    @property
    def area(self) -> float:
        """The area.

        Returns:
            The width times the height.
        """
        return self.width * self.height
