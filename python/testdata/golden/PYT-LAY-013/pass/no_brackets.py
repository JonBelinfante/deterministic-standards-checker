# python-kind: library
def f(x, y):
    if x:
        return y
    while x:
        x = not y
    return x
