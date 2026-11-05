"""Giáp P3 — muu_nam, biến thể 'face' (xem gear_muu.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_muu import make  # noqa: E402

_m, DIRS, ANIMS, ANIM_LIST = make("p3", "face")
CODE = "hero_muu_nam_p3"
RIDE_COLORS = {"pants": "#EFE8D8", "boot": "#2B2A30"}   # quần áo dài trắng, giày tối
