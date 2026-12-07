# python-kind: library
def func(a):
    try:
        pass
    except (KeyError, ValueError):
        print(a)
