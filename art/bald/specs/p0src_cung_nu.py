"""Nguồn P0 (áo lót) — cung_nu: giáp P1 CŨ (redesign/src_old) + đầu trọc sọ một bản; make_p0.py nhuộm vải trắng ngà."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bald_common as B  # noqa: E402

_m, _ = B.make("cung_nu", "p1")
import copy  # noqa: E402
DIRS = {}
for _d, _D in B.load(B.tier_spec("cung_nu", "p1")).DIRS.items():
    _D = copy.deepcopy(_D)
    _D["src"] = B._scale_head(str(B.BALD) + "/redesign/src_old/cung_nu_p1_" + _d + "_bald.png", "cung_nu", _d, _D)
    DIRS[_d] = _D
CODE = "p0src_cung_nu"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = getattr(_m, "RIDE_COLORS", None)
