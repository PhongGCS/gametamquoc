"""Giáp P4 — muu_nam, biến thể 'maskhi' (xem gear_muu.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_muu import make  # noqa: E402

_m, DIRS, ANIMS, ANIM_LIST = make("p4", "maskhi")
CODE = "hero_muu_nam_p4maskhi"
RIDE_COLORS = {"pants": "#EFE8D8", "boot": "#5A3A22"}   # quần áo dài trắng, giày tối
