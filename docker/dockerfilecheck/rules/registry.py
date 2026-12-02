# python-kind: library
"""The rules the checker runs.

A rule is added here, and nowhere else (design section 4.1). The module
holds no rule logic.
"""

__all__ = ["RULES"]

from dockerfilecheck.rules.base import Rule
from dockerfilecheck.rules.baseimage import (
    Base001,
    Base002,
    Base003,
    Base004,
)
from dockerfilecheck.rules.command import Cmd001, Cmd002, Cmd003
from dockerfilecheck.rules.copying import (
    Copy001,
    Copy002,
    Copy003,
    Layer001,
)
from dockerfilecheck.rules.misc import (
    Env001,
    Env002,
    Hlth001,
    Label001,
    Misc001,
    Misc002,
    Misc003,
    Mode001,
)
from dockerfilecheck.rules.packages import (
    Pkg001,
    Pkg002,
    Pkg003,
    Pkg004,
    Pkg005,
    Pkg006,
    Pkg007,
)
from dockerfilecheck.rules.run import (
    Run001,
    Run002,
    Run003,
    Run004,
    Run005,
    Run006,
    Run007,
    Run008,
    Run009,
)
from dockerfilecheck.rules.secret import Sec001, Sec002, Sec003, Sec004
from dockerfilecheck.rules.secretuse import Sec005
from dockerfilecheck.rules.stage import Stage001, Stage002
from dockerfilecheck.rules.structure import (
    Struct001,
    Struct002,
    Struct003,
    Struct004,
    Struct005,
    Struct006,
    Struct007,
)
from dockerfilecheck.rules.user import User001, User002
from dockerfilecheck.rules.verification import Sec006

RULES: list[type[Rule]] = [
    Struct001,
    Struct002,
    Struct003,
    Struct004,
    Struct005,
    Struct006,
    Struct007,
    Base001,
    Base002,
    Base003,
    Base004,
    Stage001,
    Stage002,
    User001,
    User002,
    Cmd001,
    Cmd002,
    Cmd003,
    Pkg001,
    Pkg002,
    Pkg003,
    Pkg004,
    Pkg005,
    Pkg006,
    Pkg007,
    Copy001,
    Copy002,
    Copy003,
    Layer001,
    Run001,
    Run002,
    Run003,
    Run004,
    Run005,
    Run006,
    Run007,
    Run008,
    Run009,
    Sec001,
    Sec002,
    Sec003,
    Sec004,
    Sec005,
    Sec006,
    Hlth001,
    Label001,
    Env001,
    Env002,
    Mode001,
    Misc001,
    Misc002,
    Misc003,
]
