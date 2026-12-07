# python-kind: library
def func(items):
    for item in items:
        def inner(out):
            out += 'x'
            return out
