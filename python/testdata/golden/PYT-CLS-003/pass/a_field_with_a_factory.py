# python-kind: library
from dataclasses import dataclass, field


@dataclass
class Holder:
    items: list[int] = field(default_factory=list)
