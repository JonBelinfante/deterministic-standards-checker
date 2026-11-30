# python-kind: library
class A:
    def method(self):
        def inner(value):
            return value

        return inner
