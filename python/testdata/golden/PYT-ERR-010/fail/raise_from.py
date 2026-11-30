# python-kind: library
def func(a):
    try:
        pass
    except ValueError as exc:
        raise Exception(a) from exc
