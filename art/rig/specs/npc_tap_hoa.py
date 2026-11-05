"""Spec rig NPC tap_hoa (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_tap_hoa_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_tap_hoa"
DIRS = make("tap_hoa", **{'feet_x': 495, 'bottom': 1096, 'neck': (480, 560), 'head': [(290, 100), (710, 100), (710, 500), (600, 545), (520, 615), (390, 615), (370, 545), (290, 520)], 'shoulder': (620, 610), 'arm': [(570, 560), (650, 580), (720, 700), (750, 780), (740, 910), (650, 910), (645, 820), (630, 760), (595, 660)], 'neck_fill': [(380, 530), (600, 530), (600, 630), (380, 630)], 'shoulder_fill': [(570, 560), (650, 580), (650, 700), (590, 700)], 'cut': [(546, 737), (798, 673)], 'elbow': (672, 705)})
ANIMS = {d: ANIM_LIST for d in DIRS}
