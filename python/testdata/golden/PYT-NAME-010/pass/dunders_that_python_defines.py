# python-kind: library
__all__ = []
__version__ = '1'


class A:
    __slots__ = ()

    def __init__(self):
        self.__dict__ = {}

    def __repr__(self):
        return 'A'

    def __eq__(self, other):
        return True

    __hash__ = None
