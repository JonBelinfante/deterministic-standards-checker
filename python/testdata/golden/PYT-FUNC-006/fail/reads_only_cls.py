# python-kind: library
class Holder:
    @classmethod
    def build(cls):
        def inner():
            return cls

        return inner
