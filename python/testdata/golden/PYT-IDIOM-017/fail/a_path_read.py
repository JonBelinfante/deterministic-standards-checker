# python-kind: library
def func(path):
    for line in path.open().readlines():
        print(line)
