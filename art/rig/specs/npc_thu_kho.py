"""Spec rig NPC thu_kho (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_thu_kho_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_thu_kho"
DIRS = make("thu_kho", **{'feet_x': 465, 'bottom': 1119, 'neck': (460, 570), 'head': [(280, 50), (700, 50), (700, 500), (580, 555), (520, 575), (450, 595), (380, 575), (340, 540), (280, 500)], 'shoulder': (630, 630), 'arm': [(560, 575), (640, 600), (700, 740), (725, 800), (705, 850), (710, 940), (622, 940), (622, 850), (600, 780), (588, 700), (570, 640)], 'neck_fill': [(370, 540), (580, 540), (580, 620), (370, 620)], 'shoulder_fill': [(560, 575), (640, 600), (640, 720), (580, 720)], 'cut': [(536, 747), (794, 717)], 'elbow': (665, 732)})
ANIMS = {d: ANIM_LIST for d in DIRS}
