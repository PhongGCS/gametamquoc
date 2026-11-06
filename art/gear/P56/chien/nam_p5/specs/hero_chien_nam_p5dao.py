"""Xem trước: P4 + khăn + đao P4."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p5", "full", weapon="gear/work/rgba/weapon_dao_p4.png")
CODE = "hero_chien_nam_p5dao"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
