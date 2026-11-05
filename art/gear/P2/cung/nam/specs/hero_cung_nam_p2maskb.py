"""Giáp P2 Bì Giáp — Thần Xạ nam, biến thể 'maskb' (xem cung_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cung_common import HERE, make  # noqa: E402,F401

_m, DIRS = make("maskb", weapon=HERE / "work/rgba/mask_b.png")
CODE = "hero_cung_nam_p2maskb"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = _m.RIDE_COLORS
