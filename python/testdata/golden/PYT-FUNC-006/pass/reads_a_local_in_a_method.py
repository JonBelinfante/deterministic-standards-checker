# python-kind: library
class Holder:
    def method(self, value):
        def inner():
            return value

        return inner
