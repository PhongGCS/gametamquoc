"""P1 + khăn vấn (để lấy lớp helm_chien_p1)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_common import make  # noqa: E402

_m, DIRS = make("chien_nu", "p2", "full")
CODE = "hero_chien_nu_p2full"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
