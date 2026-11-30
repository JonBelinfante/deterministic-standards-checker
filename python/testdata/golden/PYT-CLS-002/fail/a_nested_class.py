# python-kind: library
class A:
    pass


class B(A):
    pass


class C(B):
    pass


def make():
    class D(C):
        pass
