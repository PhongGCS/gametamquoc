"""Giáp P5 — muu_nam, biến thể 'maskhi' (xem gear_muu.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gear_muu import make  # noqa: E402

_m, DIRS, ANIMS, ANIM_LIST = make("p5", "maskhi")
CODE = "hero_muu_nam_p5maskhi"
RIDE_COLORS = {"pants": "#4A5A78", "boot": "#5A3A22"}
