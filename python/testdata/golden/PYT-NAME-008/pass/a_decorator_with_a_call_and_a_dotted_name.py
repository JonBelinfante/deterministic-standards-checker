# python-kind: library
import abc


class A:
    @abc.abstractmethod
    def method(self):
        pass

    @classmethod
    def build(cls):
        pass
