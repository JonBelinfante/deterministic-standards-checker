# python-kind: library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os


def func(items: list[os.PathLike]) -> dict[str, os.PathLike]:
    return {}
