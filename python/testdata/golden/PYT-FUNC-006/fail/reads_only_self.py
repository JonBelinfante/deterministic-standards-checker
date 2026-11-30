# python-kind: library
class Holder:
    def method(self):
        def inner():
            return self

        return inner
