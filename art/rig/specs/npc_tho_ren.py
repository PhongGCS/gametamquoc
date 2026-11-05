"""Spec rig NPC tho_ren (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_tho_ren_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_tho_ren"
DIRS = make("tho_ren", **{'feet_x': 485, 'bottom': 1111, 'neck': (440, 580), 'head': [(290, 80), (700, 80), (700, 500), (560, 545), (490, 590), (370, 590), (330, 530), (290, 500)], 'shoulder': (610, 620), 'arm': [(555, 575), (650, 590), (690, 690), (715, 800), (725, 930), (640, 930), (640, 850), (625, 760), (585, 700), (560, 650)], 'neck_fill': [(360, 540), (560, 540), (560, 620), (360, 620)], 'shoulder_fill': [(555, 575), (640, 590), (630, 700), (570, 700)], 'cut': [(535, 782), (789, 722)], 'elbow': (662, 752)})
ANIMS = {d: ANIM_LIST for d in DIRS}
