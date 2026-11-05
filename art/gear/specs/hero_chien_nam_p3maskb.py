"""Mask vũ khí (chữ nhật đặc màu b) trên giáp P3 không mũ — để tách lớp fg (bộ phận vẽ đè lên vũ khí)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p3", "face", weapon="gear/work/rgba/weapon_mask_b.png")
CODE = "hero_chien_nam_p3maskb"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
