# python-kind: library
def func(name):
    with open(name, encoding='utf-8') as handle:
        return handle.read()
