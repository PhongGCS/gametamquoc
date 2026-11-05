"""Giáp P4 — cung_nu, biến thể 'full' (xem p34_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p34_common import make  # noqa: E402

_m, DIRS = make("cung_nu", "p4", "full")
CODE = "hero_cung_nu_p4full"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
