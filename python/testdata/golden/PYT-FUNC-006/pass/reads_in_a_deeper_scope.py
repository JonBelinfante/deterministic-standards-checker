# python-kind: library
def outer(value):
    def inner():
        return [value for _ in range(3)]

    return inner
