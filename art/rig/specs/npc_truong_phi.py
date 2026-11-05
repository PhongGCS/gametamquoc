"""Spec rig NPC truong_phi (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_truong_phi_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_truong_phi"
DIRS = make("truong_phi", **{'feet_x': 525, 'bottom': 1127, 'neck': (520, 600), 'head': [(330, 80), (760, 80), (760, 520), (660, 560), (640, 650), (400, 650), (380, 560), (330, 530)], 'shoulder': (680, 650), 'arm': [(610, 580), (700, 600), (760, 680), (775, 830), (770, 940), (685, 940), (675, 840), (660, 760), (635, 700), (610, 650)], 'neck_fill': [(400, 560), (640, 560), (640, 660), (400, 660)], 'shoulder_fill': [(610, 580), (700, 600), (690, 740), (620, 740)], 'cut': [(584, 756), (840, 714)], 'elbow': (712, 735), 'talk': {'fore': [92, 114, 100, 120]}})
ANIMS = {d: ANIM_LIST for d in DIRS}
