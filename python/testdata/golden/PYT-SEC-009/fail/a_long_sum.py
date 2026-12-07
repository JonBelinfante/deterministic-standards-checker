# python-kind: library
def func(a, b, name, path):
    a.execute('DELETE FROM t WHERE ' + b + ' = 1')
