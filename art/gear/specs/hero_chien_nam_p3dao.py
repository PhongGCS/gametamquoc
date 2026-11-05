"""Xem trước: giáp P3 + mũ P3 + đao P3 cầm trên rig (bản chuẩn để đối chiếu hand_anchor.json)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p3", "full", weapon="gear/work/rgba/weapon_dao_p3.png")
CODE = "hero_chien_nam_p3dao"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
