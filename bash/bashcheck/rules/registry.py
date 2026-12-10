# python-kind: library
"""The rules that exist, in one list.

Adding a rule: write its class in a module of its family, add it
here, add its entry to bashcheck/data/rules.json if it is not there, and
add golden cases under testdata/golden/<RULE-ID>/. The tests fail until
all three exist.
"""
from __future__ import annotations

__all__ = ["RULE_CLASSES", "all_rules"]


from bashcheck.rules.arr import Arr001, Arr002
from bashcheck.rules.arr_declared import Arr003, Arr004, Arr005, Arr006
from bashcheck.rules.ban import (
    Ban001,
    Ban002,
    Ban003,
    Ban004,
    Ban005,
    Ban006,
    Ban007,
)
from bashcheck.rules.ban_input import (
    Ban008,
    Ban009,
    Ban010,
    Ban011,
    Ban012,
    Ban013,
)
from bashcheck.rules.base import Rule
from bashcheck.rules.cfg import Cfg001, Cfg002, Cfg003
from bashcheck.rules.cfg_loading import Cfg007, Cfg008
from bashcheck.rules.cfg_numbers import Cfg006
from bashcheck.rules.cfg_paths import Cfg004, Cfg005
from bashcheck.rules.cli import Cli001, Cli002, Cli003
from bashcheck.rules.cli_exits import Cli004, Cli005
from bashcheck.rules.cli_options import Cli006, Cli007, Cli008, Cli009
from bashcheck.rules.doc import Doc001
from bashcheck.rules.err import Err001, Err002, Err003, Err004
from bashcheck.rules.err_recovery import Err005, Err006, Err007
from bashcheck.rules.flo import Flo001, Flo002, Flo003, Flo004, Flo005
from bashcheck.rules.flo_loops import Flo006, Flo007, Flo008, Flo009, Flo010
from bashcheck.rules.fmt import Fmt001, Fmt002, Fmt003, Fmt004, Fmt005
from bashcheck.rules.fmt_spacing import Fmt006, Fmt007, Fmt008
from bashcheck.rules.fun import Fun001, Fun002, Fun003, Fun004
from bashcheck.rules.hdc import Hdc001, Hdc002, Hdc003, Hdc004, Hdc005
from bashcheck.rules.hdr import Hdr001, Hdr002, Hdr003, Hdr004, Hdr005
from bashcheck.rules.int_prompts import Int001, Int002, Int003, Int004, Int005
from bashcheck.rules.lay import Lay001, Lay002
from bashcheck.rules.lay_chains import Lay008, Lay009, Lay010, Lay011
from bashcheck.rules.lay_limits import Lay003, Lay004, Lay005, Lay006, Lay007
from bashcheck.rules.lib import Lib001, Lib002, Lib003
from bashcheck.rules.lib_interactive import Lib006, Lib007
from bashcheck.rules.lib_runtime import Lib004, Lib005
from bashcheck.rules.loc import Loc001
from bashcheck.rules.nam import (
    Nam001,
    Nam002,
    Nam003,
    Nam004,
    Nam005,
    Nam006,
    Nam007,
)
from bashcheck.rules.obs import Obs001, Obs002, Obs003
from bashcheck.rules.obs_traps import Obs004, Obs005, Obs006, Obs007, Obs008
from bashcheck.rules.opt import Opt001, Opt002, Opt003, Opt004
from bashcheck.rules.pip import Pip001, Pip002, Pip004, Pip005, Pip006
from bashcheck.rules.plt import Plt001, Plt002, Plt003, Plt004, Plt005
from bashcheck.rules.prs import Prs001, Prs002
from bashcheck.rules.quo import Quo001, Quo002, Quo003, Quo004, Quo005
from bashcheck.rules.req import Req001, Req002, Req003, Req004
from bashcheck.rules.sec import Sec001, Sec002
from bashcheck.rules.sec_commands import (
    Sec003,
    Sec004,
    Sec005,
    Sec006,
    Sec007,
    Sec008,
)
from bashcheck.rules.stx import Stx001, Stx002, Stx003, Stx004, Stx005
from bashcheck.rules.stx_library import Stx101, Stx102, Stx103
from bashcheck.rules.sub import Sub001, Sub002, Sub003, Sub004, Sub005
from bashcheck.rules.tir import Tir001, Tir002, Tir003, Tir004
from bashcheck.rules.unu import Unu001, Unu002, Unu003
from bashcheck.rules.ver import Ver001, Ver002
from bashcheck.rules.wsp import Wsp001, Wsp002, Wsp004
from bashcheck.rules.wsp_breaks import Wsp003, Wsp007
from bashcheck.rules.wsp_gaps import Wsp005, Wsp006

RULE_CLASSES = [
    Ban001,
    Ban002,
    Ban003,
    Ban004,
    Ban005,
    Ban006,
    Ban007,
    Ban008,
    Ban009,
    Ban010,
    Ban011,
    Ban012,
    Ban013,
    Arr001,
    Arr002,
    Arr003,
    Arr004,
    Arr005,
    Arr006,
    Fun001,
    Fun002,
    Fun003,
    Fun004,
    Hdr001,
    Hdr002,
    Hdr003,
    Hdr004,
    Hdr005,
    Req001,
    Req002,
    Req003,
    Req004,
    Cli001,
    Cli002,
    Cli003,
    Cli004,
    Cli005,
    Cli006,
    Cli007,
    Cli008,
    Cli009,
    Loc001,
    Opt001,
    Opt002,
    Opt003,
    Opt004,
    Ver001,
    Ver002,
    Hdc001,
    Hdc002,
    Hdc003,
    Hdc004,
    Hdc005,
    Sub001,
    Sub002,
    Sub003,
    Sub004,
    Sub005,
    Lib001,
    Lib002,
    Lib003,
    Lib004,
    Lib005,
    Lib006,
    Lib007,
    Int001,
    Int002,
    Int003,
    Int004,
    Int005,
    Doc001,
    Nam001,
    Nam002,
    Nam003,
    Nam004,
    Nam005,
    Nam006,
    Nam007,
    Unu001,
    Unu002,
    Unu003,
    Stx001,
    Stx002,
    Stx003,
    Stx004,
    Stx005,
    Stx101,
    Stx102,
    Stx103,
    Plt001,
    Plt002,
    Plt003,
    Plt004,
    Plt005,
    Tir001,
    Tir002,
    Tir003,
    Tir004,
    Err001,
    Err002,
    Err003,
    Err004,
    Err005,
    Err006,
    Err007,
    Obs001,
    Obs002,
    Obs003,
    Obs004,
    Obs005,
    Obs006,
    Obs007,
    Obs008,
    Cfg001,
    Cfg002,
    Cfg003,
    Cfg004,
    Cfg005,
    Cfg006,
    Cfg007,
    Cfg008,
    Sec001,
    Sec002,
    Sec003,
    Sec004,
    Sec005,
    Sec006,
    Sec007,
    Sec008,
    Flo001,
    Flo002,
    Flo003,
    Flo004,
    Flo005,
    Flo006,
    Flo007,
    Flo008,
    Flo009,
    Flo010,
    Pip001,
    Pip002,
    Pip004,
    Pip005,
    Pip006,
    Fmt001,
    Fmt002,
    Fmt003,
    Fmt004,
    Fmt005,
    Fmt006,
    Fmt007,
    Fmt008,
    Prs001,
    Prs002,
    Quo001,
    Quo002,
    Quo003,
    Quo004,
    Quo005,
    Lay001,
    Lay002,
    Lay003,
    Lay004,
    Lay005,
    Lay006,
    Lay007,
    Lay008,
    Lay009,
    Lay010,
    Lay011,
    Wsp001,
    Wsp002,
    Wsp003,
    Wsp004,
    Wsp005,
    Wsp006,
    Wsp007,
]


def all_rules() -> list[Rule]:
    """One instance of each rule, in rule ID order.

    Returns:
        The rules.
    """
    return sorted(
        (cls() for cls in RULE_CLASSES), key=lambda rule: rule.rule_id
    )
