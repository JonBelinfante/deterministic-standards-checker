# python-kind: library
class First:
    def __eq__(self, other):
        return True


class Second:
    def __hash__(self):
        return 1
