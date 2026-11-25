"""The rules the checker runs. A rule is added here, and nowhere else (design section 4.1). Holds no rule logic."""
from typing import List, Type

from .base import Rule
from .baseimage import Base001, Base002, Base003, Base004
from .cmd import Cmd001, Cmd002, Cmd003
from .copying import Copy001, Copy002, Copy003, Layer001
from .misc import Env001, Env002, Hlth001, Label001, Misc001, Misc002, Misc003, Mode001
from .packages import Pkg001, Pkg002, Pkg003, Pkg004, Pkg005, Pkg006, Pkg007
from .run import Run001, Run002, Run003, Run004, Run005, Run006, Run007, Run008, Run009
from .stage import Stage001, Stage002
from .secrets import Sec001, Sec002, Sec003, Sec004, Sec005, Sec006
from .struct import Struct001, Struct002, Struct003, Struct004, Struct005, Struct006, Struct007
from .user import User001, User002

RULES: List[Type[Rule]] = [
    Struct001, Struct002, Struct003, Struct004, Struct005, Struct006, Struct007,
    Base001, Base002, Base003, Base004, Stage001, Stage002, User001, User002, Cmd001, Cmd002, Cmd003,
    Pkg001, Pkg002, Pkg003, Pkg004, Pkg005, Pkg006, Pkg007, Copy001, Copy002, Copy003, Layer001,
    Run001, Run002, Run003, Run004, Run005, Run006, Run007, Run008, Run009,
    Sec001, Sec002, Sec003, Sec004, Sec005, Sec006, Hlth001, Label001, Env001, Env002, Mode001, Misc001, Misc002, Misc003,
]
