"""Đo cũ/mới: giáp P2 + khăn, cầm cung GỐC (như sheet cũ) — chỉ để so khớp thân, không giao."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cung_common import HERE, make  # noqa: E402,F401

_m, DIRS = make("bow", show_weapon=True)
CODE = "hero_cung_nam_p2bowold"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
