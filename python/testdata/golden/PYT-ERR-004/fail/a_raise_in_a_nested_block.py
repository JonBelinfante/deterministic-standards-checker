# python-kind: library
def func(a):
    try:
        pass
    except ValueError:
        if a:
            raise KeyError(a)
