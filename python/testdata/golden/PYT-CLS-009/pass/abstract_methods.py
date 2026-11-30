# python-kind: library
from abc import ABC, abstractmethod


class Base(ABC):
    @abstractmethod
    def method(self):
        pass
