# python-kind: library
"""A point."""

__all__ = ["Point"]


class Point(object):
    """A point."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return "Point(%d, %d)" % (self.x, self.y)
