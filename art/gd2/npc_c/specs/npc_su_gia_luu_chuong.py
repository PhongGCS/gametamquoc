"""Spec rig NPC su_gia_luu_chuong (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402
from params import P  # noqa: E402

CODE = "npc_su_gia_luu_chuong"
DIRS = make("su_gia_luu_chuong", **P["su_gia_luu_chuong"])
ANIMS = {d: ANIM_LIST for d in DIRS}
