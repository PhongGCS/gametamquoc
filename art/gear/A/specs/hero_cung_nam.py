"""Bản sao rig gốc hero_cung_nam (giữ nguyên) để dựng rigdata trong gear/A/godot (không đụng art/rig/godot)."""
import importlib.util
from pathlib import Path

_A = Path(__file__).resolve().parents[3]
_s = importlib.util.spec_from_file_location("orig", _A / "rig/specs/hero_cung_nam.py")
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
DIRS, ANIMS, ANIM_LIST, CODE = _m.DIRS, _m.ANIMS, _m.ANIM_LIST, _m.CODE
RIDE_COLORS = getattr(_m, "RIDE_COLORS", None)
