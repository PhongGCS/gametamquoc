"""Mask vũ khí màu a (lớp fg)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p4", "face", weapon="gear/work/rgba/weapon_mask_a.png")
CODE = "hero_chien_nam_p4maska"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
