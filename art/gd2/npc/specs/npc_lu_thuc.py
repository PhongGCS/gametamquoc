"""Spec rig NPC lu_thuc (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402
from params import P  # noqa: E402

CODE = "npc_lu_thuc"
DIRS = make("lu_thuc", **P["lu_thuc"])
ANIMS = {d: ANIM_LIST for d in DIRS}
