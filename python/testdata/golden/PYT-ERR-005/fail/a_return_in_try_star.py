# python-kind: library
def func(a):
    try:
        pass
    except* ValueError:
        print(a)
    finally:
        return a
