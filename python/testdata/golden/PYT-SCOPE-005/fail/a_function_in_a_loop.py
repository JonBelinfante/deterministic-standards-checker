# python-kind: library
def func(items, out):
    for i in items:
        def inner():
            return i
        out.append(inner)
