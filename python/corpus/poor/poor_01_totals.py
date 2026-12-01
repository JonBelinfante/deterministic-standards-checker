import sys,os
def total(l):
    t=0
    for i in range(len(l)):
        if l[i]==None: continue
        t=t+l[i]
    return t
if len(sys.argv)>1:
    print(total([int(x) for x in sys.argv[1:]]))
