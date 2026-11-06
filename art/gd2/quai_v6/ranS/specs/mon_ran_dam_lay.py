"""
Spec rig S — mon_ran_dam_lay (Rắn Đầm Lầy, vùng 2 Đầm Lầy Cự Lộc). Ảnh gốc: 1 tấm pro 3 hướng
(source/raw/ran_sheet3_v1.png) tách nền -> work/rgba/ran_<dir>.png. Rig chung: specs/rig_s_common.py.
Hàng (MON_ROWS): idle 4 · walk 6 (trườn lượn sóng) · attack 6 (ngóc đầu mổ, 12 fps, frame 4 trúng) · hurt 2 · die 6.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig_s_common import ANIM_LIST, make_dir  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_ran_dam_lay"

# side: chóp đuôi bên trái -> thân nằm ngang -> khúc ngoặt -> cổ dựng -> khớp đầu
SIDE = make_dir(
    str(RGBA / "ran_side.png"),
    pts=[(62, 308), (150, 320), (240, 323), (325, 327), (400, 340), (462, 352), (507, 312), (512, 250), (500, 192)],
    root_seg=3, feet_x=390, bbox_h=339, dname="side",
    head_poly=[(420, 30), (700, 30), (700, 178), (612, 178), (560, 192), (545, 200), (520, 195), (470, 186), (420, 186)],
    tongue_poly=[(614, 181), (670, 179), (670, 230), (605, 230)], tongue_root=(628, 176))

DOWN = make_dir(
    str(RGBA / "ran_down.png"),
    pts=[(58, 64), (135, 100), (215, 112), (290, 128), (300, 165), (215, 195), (130, 225), (78, 290),
         (95, 360), (170, 400), (245, 440), (300, 470), (305, 390), (303, 320), (300, 285)],
    root_seg=10, feet_x=250, bbox_h=466, dname="down", neck_z=8,
    head_poly=[(228, 172), (385, 172), (395, 300), (330, 300), (318, 318), (282, 318), (270, 300), (208, 290), (208, 235), (220, 195)])

UP = make_dir(
    str(RGBA / "ran_up.png"),
    pts=[(505, 480), (420, 500), (330, 505), (240, 500), (150, 480), (140, 452), (230, 445), (300, 425),
         (260, 385), (175, 380), (150, 300), (150, 230), (150, 165)],
    root_seg=8, feet_x=230, bbox_h=491, dname="up",
    head_poly=[(50, 30), (260, 30), (260, 175), (200, 160), (150, 168), (100, 160), (50, 175)])

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIMS = {d: ANIM_LIST for d in DIRS}
