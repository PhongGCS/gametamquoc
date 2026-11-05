"""Giáp P1 Bố Y — Quân Sư nam, biến thể 'maskb' (xem gear_muu.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_muu import make  # noqa: E402

_m, DIRS, ANIMS, ANIM_LIST = make("p2", "maskb")
CODE = "hero_muu_nam_p2maskb"
RIDE_COLORS = {"pants": "#D8C3A0", "boot": "#5A3A22"}   # P1: quần vải be, giày vải nâu sẫm
