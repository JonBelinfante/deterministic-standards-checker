# python-kind: library
with open('a', encoding='utf-8') as first:
    for item in first:
        with open(item, encoding='utf-8') as second:
            pass
