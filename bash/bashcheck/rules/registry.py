"""The rules that exist, in one list.

Adding a rule: write its class in the module for its family, add it here, add its entry to
bashcheck/data/rules.json if it is not there, and add golden cases under
testdata/golden/<RULE-ID>/. The tests fail until all three exist.
"""
from __future__ import annotations


from .ban import Ban001, Ban002, Ban003, Ban004, Ban005, Ban006, Ban007, Ban008, Ban009, Ban010, Ban011, Ban012, Ban013
from .arr import Arr001, Arr002, Arr003, Arr004, Arr005, Arr006
from .base import Rule
from .cfg import Cfg001, Cfg002, Cfg003, Cfg004, Cfg005, Cfg006, Cfg007, Cfg008
from .cli import Cli001, Cli002, Cli003, Cli004, Cli005, Cli006, Cli007, Cli008, Cli009
from .doc import Doc001
from .err import Err001, Err002, Err003, Err004, Err005, Err006, Err007
from .flo import Flo001, Flo002, Flo003, Flo004, Flo005, Flo006, Flo007, Flo008, Flo009, Flo010
from .fmt import Fmt001, Fmt002, Fmt003, Fmt004, Fmt005, Fmt006, Fmt007, Fmt008
from .fun import Fun001, Fun002, Fun003, Fun004
from .hdr import Hdr001, Hdr002, Hdr003, Hdr004, Hdr005
from .hdc import Hdc001, Hdc002, Hdc003, Hdc004, Hdc005
from .loc import Loc001
from .nam import Nam001, Nam002, Nam003, Nam004, Nam005, Nam006, Nam007
from .obs import Obs001, Obs002, Obs003, Obs004, Obs005, Obs006, Obs007, Obs008
from .opt import Opt001, Opt002, Opt003, Opt004
from .pip import Pip001, Pip002, Pip004, Pip005, Pip006
from .prs import Prs001, Prs002
from .lib import Lib001, Lib002, Lib003, Lib004, Lib005
from .lay import Lay001, Lay002, Lay003, Lay004, Lay005, Lay006, Lay007, Lay008, Lay009, Lay010, Lay011
from .quo import Quo001, Quo002, Quo003, Quo004, Quo005
from .req import Req001, Req002, Req003, Req004
from .sec import Sec001, Sec002, Sec003, Sec004, Sec005, Sec006, Sec007, Sec008
from .stx import Stx001, Stx002, Stx003, Stx004, Stx005, Stx101, Stx102, Stx103
from .sub import Sub001, Sub002, Sub003, Sub004, Sub005
from .plt import Plt001, Plt002, Plt003, Plt004, Plt005
from .tir import Tir001, Tir002, Tir003, Tir004
from .unu import Unu001, Unu002, Unu003
from .ver import Ver001, Ver002
from .wsp import Wsp001, Wsp002, Wsp003, Wsp004, Wsp005, Wsp006, Wsp007

RULE_CLASSES = [
    Ban001, Ban002, Ban003, Ban004, Ban005, Ban006, Ban007, Ban008, Ban009, Ban010, Ban011, Ban012, Ban013,
    Arr001, Arr002, Arr003, Arr004, Arr005, Arr006,
    Fun001, Fun002, Fun003, Fun004,
    Hdr001, Hdr002, Hdr003, Hdr004, Hdr005,
    Req001, Req002, Req003, Req004,
    Cli001, Cli002, Cli003, Cli004, Cli005, Cli006, Cli007, Cli008, Cli009,
    Loc001, Opt001, Opt002, Opt003, Opt004, Ver001, Ver002,
    Hdc001, Hdc002, Hdc003, Hdc004, Hdc005,
    Sub001, Sub002, Sub003, Sub004, Sub005,
    Lib001, Lib002, Lib003, Lib004, Lib005,
    Doc001, Nam001, Nam002, Nam003, Nam004, Nam005, Nam006, Nam007, Unu001, Unu002, Unu003,
    Stx001, Stx002, Stx003, Stx004, Stx005, Stx101, Stx102, Stx103,
    Plt001, Plt002, Plt003, Plt004, Plt005,
    Tir001, Tir002, Tir003, Tir004,
    Err001, Err002, Err003, Err004, Err005, Err006, Err007,
    Obs001, Obs002, Obs003, Obs004, Obs005, Obs006, Obs007, Obs008,
    Cfg001, Cfg002, Cfg003, Cfg004, Cfg005, Cfg006, Cfg007, Cfg008,
    Sec001, Sec002, Sec003, Sec004, Sec005, Sec006, Sec007, Sec008,
    Flo001, Flo002, Flo003, Flo004, Flo005, Flo006, Flo007, Flo008, Flo009, Flo010,
    Pip001, Pip002, Pip004, Pip005, Pip006,
    Fmt001, Fmt002, Fmt003, Fmt004, Fmt005, Fmt006, Fmt007, Fmt008,
    Prs001, Prs002,
    Quo001, Quo002, Quo003, Quo004, Quo005,
    Lay001, Lay002, Lay003, Lay004, Lay005, Lay006, Lay007, Lay008, Lay009, Lay010, Lay011,
    Wsp001, Wsp002, Wsp003, Wsp004, Wsp005, Wsp006, Wsp007,
]


def all_rules() -> list[Rule]:
    """One instance of each rule, in rule ID order."""
    return sorted((cls() for cls in RULE_CLASSES), key=lambda rule: rule.id)
