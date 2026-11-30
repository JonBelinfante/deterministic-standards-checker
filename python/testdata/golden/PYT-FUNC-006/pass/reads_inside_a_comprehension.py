# python-kind: library
def outer(items):
    limit = 1

    def inner():
        return [i for i in items if i > limit]

    return inner
