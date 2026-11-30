# python-kind: library
def outer():
    value = 1

    def first():
        return value

    def second():
        return 2

    return first, second
