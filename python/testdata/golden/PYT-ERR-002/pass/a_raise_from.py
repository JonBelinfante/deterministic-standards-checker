# python-kind: library
def func(a):
    try:
        pass
    except Exception as exc:
        raise ValueError(a) from exc
