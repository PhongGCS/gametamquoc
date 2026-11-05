"""Spec rig NPC ma_phu (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_ma_phu_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_ma_phu"
DIRS = make("ma_phu", **{'feet_x': 490, 'bottom': 1115, 'neck': (490, 560), 'head': [(290, 80), (710, 80), (710, 500), (600, 550), (560, 575), (420, 575), (380, 545), (290, 500)], 'shoulder': (620, 630), 'arm': [(560, 580), (640, 600), (690, 680), (705, 760), (720, 910), (640, 910), (630, 800), (605, 730), (580, 660)], 'neck_fill': [(400, 530), (600, 530), (600, 610), (400, 610)], 'shoulder_fill': [(560, 580), (640, 600), (630, 720), (575, 720)], 'cut': [(523, 719), (777, 665)], 'elbow': (650, 692)})
ANIMS = {d: ANIM_LIST for d in DIRS}
