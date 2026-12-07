# python-kind: library
def outer():
    def inner():
        return len([])

    return inner
