"""Lớp tóc — cung_nu: đầu gốc (P1, biến thể hair), chỉ phần head (xem bald_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bald_common import make_hair  # noqa: E402

_m, DIRS = make_hair("cung_nu")
CODE = "hair_cung_nu"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = None
