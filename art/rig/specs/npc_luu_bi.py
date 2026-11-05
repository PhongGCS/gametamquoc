"""Spec rig NPC luu_bi (chỉ hướng down). Toạ độ theo art/npc/work/rgba/npc_luu_bi_v1.png. Xem npc_common.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from npc_common import ANIM_LIST, make  # noqa: E402

CODE = "npc_luu_bi"
DIRS = make("luu_bi", **{'feet_x': 520, 'bottom': 1127, 'neck': (520, 560), 'head': [(320, 30), (760, 30), (760, 530), (650, 548), (600, 566), (430, 566), (380, 548), (320, 535)], 'shoulder': (650, 610), 'arm': [(605, 590), (700, 610), (800, 780), (775, 835), (760, 915), (665, 915), (655, 845), (625, 760), (605, 680)], 'neck_fill': [(420, 530), (620, 530), (620, 600), (420, 600)], 'shoulder_fill': [(600, 580), (690, 600), (670, 720), (600, 720)], 'over': [[(540, 735), (580, 705), (640, 775), (705, 865), (775, 955), (765, 1000), (720, 995), (655, 905), (590, 815)]], 'cut': [(568, 741), (822, 689)], 'elbow': (695, 715)})
ANIMS = {d: ANIM_LIST for d in DIRS}
