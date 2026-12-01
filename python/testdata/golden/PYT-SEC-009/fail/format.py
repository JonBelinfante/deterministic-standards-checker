# python-kind: library
def func(a, b, name, path):
    a.execute('SELECT * FROM t WHERE a = {}'.format(b))
