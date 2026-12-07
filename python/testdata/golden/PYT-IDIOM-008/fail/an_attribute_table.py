# python-kind: library
def func(holder, key):
    return holder.table[key] if key in holder.table else 0
