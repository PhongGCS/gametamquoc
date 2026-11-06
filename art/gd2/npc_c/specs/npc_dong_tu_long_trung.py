"""Spec rig NPC dong_tu_long_trung (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402
from params import P  # noqa: E402

CODE = "npc_dong_tu_long_trung"
DIRS = make("dong_tu_long_trung", **P["dong_tu_long_trung"])
ANIMS = {d: ANIM_LIST for d in DIRS}
