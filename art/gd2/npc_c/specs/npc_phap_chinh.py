"""Spec rig NPC phap_chinh (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402
from params import P  # noqa: E402

CODE = "npc_phap_chinh"
DIRS = make("phap_chinh", **P["phap_chinh"])
ANIMS = {d: ANIM_LIST for d in DIRS}
