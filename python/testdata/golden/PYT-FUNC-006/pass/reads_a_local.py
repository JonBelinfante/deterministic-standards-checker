# python-kind: library
def outer():
    value = 1

    def inner():
        return value

    return inner
