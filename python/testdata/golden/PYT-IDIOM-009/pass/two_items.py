# python-kind: library
def func(first, second):
    with open(first, encoding='utf-8') as one, open(second, encoding='utf-8') as two:
        return one.read() + two.read()
