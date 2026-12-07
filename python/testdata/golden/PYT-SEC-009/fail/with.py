# python-kind: library
def func(a, b, name, path):
    a.execute(f'WITH x AS (SELECT {b}) SELECT 1')
