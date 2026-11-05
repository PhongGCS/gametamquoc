"""P1 + đầu gốc (kiểm tra ghép lớp tóc hair_chien_nam)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nam", "p1", "hair")
CODE = "hero_chien_nam_p1hair"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
