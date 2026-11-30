# python-kind: library
VALUE = 1


def outer():
    def inner():
        return VALUE

    return inner
