# python-kind: library
def func(a):
    try:
        pass
    except ValueError:
        try:
            pass
        except KeyError as inner:
            raise TypeError(a) from inner
