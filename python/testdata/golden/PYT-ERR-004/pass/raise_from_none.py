# python-kind: library
def func(a):
    try:
        pass
    except ValueError:
        raise KeyError(a) from None
