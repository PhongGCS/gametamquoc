"""Thân đầu trọc — chien_nam p3 (xem bald_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bald_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p3")
CODE = "hero_chien_nam_p3"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = getattr(_m, "RIDE_COLORS", None)
