# python-kind: library
def func(items, out):
    for i in items:
        out.append(lambda: i)
