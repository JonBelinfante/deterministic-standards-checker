# python-kind: library
from typing import *
def process(a, b, c, d, e, f, g):
    global counter
    if a:
        if b:
            if c:
                if d:
                    return eval(e)
    counter = 1
    x = lambda y: y + 1
    return list(map(lambda z: z * 2, f))
