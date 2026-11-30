# python-kind: library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


value = Path.cwd()
