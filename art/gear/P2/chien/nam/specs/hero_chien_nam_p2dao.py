"""Xem trước: P1 + khăn + đao P1."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p2", "full", weapon="gear/work/rgba/weapon_dao_p2.png")
CODE = "hero_chien_nam_p2dao"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
