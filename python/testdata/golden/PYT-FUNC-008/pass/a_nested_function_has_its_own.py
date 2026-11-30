# python-kind: library
def outer(a):
    if a == 0:
        return 0
    if a == 1:
        return 1
    if a == 2:
        return 2
    return a


def other(a):
    def inner():
        return 1

    return inner
