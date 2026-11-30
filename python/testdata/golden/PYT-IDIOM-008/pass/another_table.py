# python-kind: library
def func(table, key, other):
    if key in table:
        return other[key]
    return 0
