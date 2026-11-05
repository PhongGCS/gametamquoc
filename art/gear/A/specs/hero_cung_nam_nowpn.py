"""hero_cung_nam KHÔNG vũ khí (nền để ghép vũ khí theo hand_anchor khi kiểm chứng / xem trước)."""
import copy
import importlib.util
from pathlib import Path

_A = Path(__file__).resolve().parents[3]
_s = importlib.util.spec_from_file_location("orig", _A / "rig/specs/hero_cung_nam.py")
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
DIRS = copy.deepcopy(_m.DIRS)
for _D in DIRS.values():
    for _p in _D["parts"]:
        if _p["name"] == "weapon":
            _p["visible"] = False
ANIMS, ANIM_LIST = _m.ANIMS, _m.ANIM_LIST
CODE = "hero_cung_nam_nowpn"
RIDE_COLORS = getattr(_m, "RIDE_COLORS", None)
