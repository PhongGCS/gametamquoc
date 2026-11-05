"""Giáp P3 — cung_nam, biến thể 'maska' (xem p34_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p34_common import make  # noqa: E402

_m, DIRS = make("cung_nam", "p3", "maska")
CODE = "hero_cung_nam_p3maska"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
