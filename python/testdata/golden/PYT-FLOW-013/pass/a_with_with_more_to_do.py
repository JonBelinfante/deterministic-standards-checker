# python-kind: library
with open('a', encoding='utf-8') as first:
    print(first)
    with open('b', encoding='utf-8') as second:
        pass
