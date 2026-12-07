# python-kind: library
import os, json
def report(p, verbose = False, items = []):
    f = open(p)
    d = json.load(f)
    for k in d.keys():
        if verbose == True:
            print("key: %s" % k)
        items.append(k)
    return items
