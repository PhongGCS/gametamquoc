"""Giáp P3 Thiết Giáp — Mãnh Tướng nam, biến thể 'full' (xem gear_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p3", "full")
CODE = "hero_chien_nam_p3full"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
