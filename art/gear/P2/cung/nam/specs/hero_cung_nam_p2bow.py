"""Giáp P2 Bì Giáp — Thần Xạ nam, biến thể 'bow' (xem trước cầm cung P2) (xem cung_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cung_common import HERE, make  # noqa: E402,F401

_m, DIRS = make("bow", weapon=HERE.parents[2] / "A/work/rgba/weapon_cung_p2.png")
for _D in DIRS.values():                 # cung P2 (nhánh A): tay cầm giữa thân
    for _p in _D["parts"]:
        if _p["name"] == "weapon":
            _p["grip_frac"], _p["height_frac"] = 0.5, 0.55
CODE = "hero_cung_nam_p2bow"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
