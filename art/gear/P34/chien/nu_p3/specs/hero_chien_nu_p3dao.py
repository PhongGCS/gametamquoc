"""Xem trước: P3 + khăn + đao P3."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nu", "p3", "full", weapon="gear/work/rgba/weapon_dao_p3.png")
CODE = "hero_chien_nu_p3dao"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
