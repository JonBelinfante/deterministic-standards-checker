# python-kind: library
def func(a):
    try:
        pass
    except ValueError as exc:
        raise KeyError(a) from exc
