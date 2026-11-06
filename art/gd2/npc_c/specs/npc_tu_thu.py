"""Spec rig NPC tu_thu (GĐ2, chỉ hướng down). Toạ độ: specs/params.py. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402
from params import P  # noqa: E402

CODE = "npc_tu_thu"
DIRS = make("tu_thu", **P["tu_thu"])
ANIMS = {d: ANIM_LIST for d in DIRS}
