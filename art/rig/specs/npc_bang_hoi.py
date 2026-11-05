"""Spec rig NPC bang_hoi (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_bang_hoi_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_bang_hoi"
DIRS = make("bang_hoi", **{'feet_x': 520, 'bottom': 1115, 'neck': (500, 580), 'head': [(380, 40), (730, 40), (730, 510), (620, 545), (560, 560), (530, 605), (430, 605), (400, 545), (360, 480), (345, 430), (338, 330), (345, 260), (380, 180)], 'shoulder': (670, 620), 'arm': [(590, 560), (680, 580), (745, 660), (750, 800), (755, 930), (668, 930), (663, 840), (645, 760), (620, 700), (595, 640)], 'neck_fill': [(410, 550), (620, 550), (620, 630), (410, 630)], 'shoulder_fill': [(590, 560), (680, 580), (670, 720), (610, 720)], 'cut': [(576, 749), (834, 715)], 'elbow': (705, 732)})
ANIMS = {d: ANIM_LIST for d in DIRS}
