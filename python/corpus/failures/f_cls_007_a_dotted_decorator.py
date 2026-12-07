# python-kind: library
"""A sample that breaks PYT-CLS-007."""

__all__ = ["Holder"]

import builtins


class Holder:
    @builtins.staticmethod
    def helper() -> None:
        pass
