# python-kind: library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from abc import ABC


class Base(ABC):
    pass
