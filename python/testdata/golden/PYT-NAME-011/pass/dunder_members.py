# python-kind: library
class A:
    def __init__(self):
        self.__dict__ = {}

    def __repr__(self):
        return 'A'
