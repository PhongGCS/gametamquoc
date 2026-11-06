"""Spec rig NPC gia_cat_luong (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402
from params import P  # noqa: E402

CODE = "npc_gia_cat_luong"
DIRS = make("gia_cat_luong", **P["gia_cat_luong"])
ANIMS = {d: ANIM_LIST for d in DIRS}
