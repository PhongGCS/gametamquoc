"""Giáp P4 Bố Y — Mãnh Tướng nam, sheet giáp (đầu không khăn)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p5", "face")
CODE = "hero_chien_nam_p5"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
