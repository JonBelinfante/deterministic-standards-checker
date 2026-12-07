# python-kind: library
class Holder:
    def set_value(self, value):
        if value < 0:
            raise ValueError
        self._value = value
