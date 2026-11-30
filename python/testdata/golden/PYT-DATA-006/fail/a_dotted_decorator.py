# python-kind: library
import dataclasses


@dataclasses.dataclass
class Holder:
    items: list[int] = []
