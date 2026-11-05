"""Spec rig NPC thuong_nhan (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_thuong_nhan_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_thuong_nhan"
DIRS = make("thuong_nhan", **{'feet_x': 450, 'bottom': 1107, 'neck': (440, 580), 'head': [(130, 90), (790, 90), (790, 420), (660, 470), (640, 520), (560, 560), (450, 600), (430, 635), (350, 635), (330, 560), (270, 520), (250, 420), (130, 400)], 'shoulder': (640, 640), 'arm': [(570, 590), (650, 610), (700, 700), (728, 775), (718, 830), (718, 905), (632, 905), (630, 830), (605, 770), (590, 690)], 'neck_fill': [(330, 540), (580, 540), (580, 650), (330, 650)], 'shoulder_fill': [(570, 590), (650, 610), (640, 730), (590, 730)], 'cut': [(538, 745), (796, 711)], 'elbow': (667, 728)})
ANIMS = {d: ANIM_LIST for d in DIRS}
