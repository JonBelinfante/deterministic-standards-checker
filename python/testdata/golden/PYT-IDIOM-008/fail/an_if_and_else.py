# python-kind: library
def func(table, key):
    if key in table:
        value = table[key]
    else:
        value = 0
    return value
