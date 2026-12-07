# python-kind: library
def func(a):
    try:
        pass
    except ValueError:
        def inner():
            raise KeyError(a)
