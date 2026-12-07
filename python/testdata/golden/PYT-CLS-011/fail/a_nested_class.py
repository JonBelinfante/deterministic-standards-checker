# python-kind: library
class Outer:
    class Inner:
        def __le__(self, other):
            return True
