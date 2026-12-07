# python-kind: library
"""The rules the checker runs (design section 4.1).

A rule is added here, and nowhere else. It holds no rule logic.
"""

from __future__ import annotations

__all__ = ["RULES"]

from composecheck.rules.declared import (
    Config001,
    Config003,
    Config004,
    Secret001,
    Secret003,
    Secret004,
)
from composecheck.rules.environment import (
    Env001,
    Env002,
    Env003,
    Env004,
    Secret005,
    Secret006,
)
from composecheck.rules.layout import Layout001, Layout002
from composecheck.rules.names import (
    Config002,
    Naming001,
    Naming002,
    Naming003,
    Network002,
    Secret002,
    Service002,
    Volume002,
)
from composecheck.rules.ports import Env005
from composecheck.rules.resources import (
    Network001,
    Network003,
    Volume001,
    Volume003,
    Volume004,
    Volume005,
)
from composecheck.rules.secret import Secret007, Secret008
from composecheck.rules.service import (
    Service001,
    Service003,
    Service004,
    Service005,
    Service006,
)
from composecheck.rules.structure import (
    Struct001,
    Struct002,
    Struct003,
    Struct004,
    Struct005,
    Struct006,
    Struct007,
)

RULES = [
    Struct001,
    Struct002,
    Struct003,
    Struct004,
    Struct005,
    Struct006,
    Struct007,
    Layout001,
    Layout002,
    Service001,
    Service002,
    Service003,
    Service004,
    Service005,
    Service006,
    Network001,
    Network002,
    Network003,
    Volume001,
    Volume002,
    Volume003,
    Volume004,
    Volume005,
    Secret001,
    Secret002,
    Secret003,
    Secret004,
    Config001,
    Config002,
    Config003,
    Config004,
    Naming001,
    Naming002,
    Naming003,
    Env001,
    Env002,
    Env003,
    Env004,
    Env005,
    Secret005,
    Secret006,
    Secret007,
    Secret008,
]
