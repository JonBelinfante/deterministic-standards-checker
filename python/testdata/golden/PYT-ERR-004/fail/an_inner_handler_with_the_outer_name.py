# python-kind: library
def func(a):
    try:
        pass
    except ValueError as exc:
        try:
            pass
        except KeyError:
            raise TypeError(a) from exc
