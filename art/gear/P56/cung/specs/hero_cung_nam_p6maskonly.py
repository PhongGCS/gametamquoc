"""Giáp P6 — cung_nam, biến thể 'maskonly' (xem p56_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p56_common import make  # noqa: E402

_m, DIRS = make("cung_nam", "p6", "maskonly")
CODE = "hero_cung_nam_p6maskonly"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
