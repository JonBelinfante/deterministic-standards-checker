# python-kind: library
def func(name):
    handle = open(name, encoding='utf-8')
    return handle.read()
