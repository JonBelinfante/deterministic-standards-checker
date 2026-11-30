# python-kind: library
def outer(value):
    def inner():
        return value

    return inner
