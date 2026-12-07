# python-kind: library
import typing
from typing import override


class Holder:
    """Hold a thing."""

    @override
    def method(self):
        pass

    @typing.override
    def other(self):
        pass
