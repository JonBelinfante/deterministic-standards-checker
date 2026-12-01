# python-kind: library
def func(items):
    def inner(i):
        return i
    for i in items:
        inner(i)
