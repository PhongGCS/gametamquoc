"""Đầu đội mũ — cung_nu p2 (biến thể full, chỉ phần head; xem bald_common.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bald_common import make_helm  # noqa: E402

_m, DIRS = make_helm("cung_nu", "p2")
CODE = "helmhead_cung_nu_p2"
ANIMS = _m.ANIMS
ANIM_LIST = _m.ANIM_LIST
RIDE_COLORS = None
