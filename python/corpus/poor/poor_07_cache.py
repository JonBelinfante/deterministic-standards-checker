# python-kind: library
import time
cache = {}
def get(key):
    if key in cache.keys():
        return cache[key]
    value = compute(key)
    cache[key] = value
    return value
def compute(key):
    time.sleep(5)
    return key * 60
