# python-kind: library
def func(a):
    try:
        raise KeyError(a)
    except ValueError:
        print(a)
