# python-kind: library
def func(handle):
    for line in handle.read().splitlines():
        print(line)
