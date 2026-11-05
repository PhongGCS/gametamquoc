"""Spec rig NPC quan_vu (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_quan_vu_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_quan_vu"
DIRS = make("quan_vu", **{'feet_x': 525, 'bottom': 1127, 'neck': (520, 590), 'head': [(340, 80), (760, 80), (760, 640), (690, 640), (650, 600), (640, 870), (420, 870), (400, 580), (340, 540)], 'shoulder': (690, 660), 'arm': [(650, 640), (700, 630), (755, 700), (765, 830), (770, 940), (685, 940), (672, 840), (655, 760)], 'neck_fill': [(400, 560), (650, 560), (650, 700), (400, 700)], 'shoulder_fill': [(640, 620), (720, 630), (700, 760), (640, 760)], 'cut': [(586, 757), (844, 723)], 'elbow': (715, 740), 'talk': {'z': {'arm': 11, 'forearm': 10}}})
ANIMS = {d: ANIM_LIST for d in DIRS}
