"""
Spec rig — mon_quan_vien_thuat (Quân Viên Thuật, H, vùng 4 cấp 74). Ảnh gốc work/rgba/quan_vien_thuat_<dir>_rig.png
(nano down, pro up/side). Giáo w_thuong.png dùng lại (quai_v3, gốc GĐ1). Đòn: đâm giáo (h_common.thrust).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_quan_vien_thuat"
H = 95
WPN = str(RGBA / "w_thuong.png")
W_H, W_GRIP = 0.76, 0.7
DT, ST = -12, -35
S = lambda d: str(RGBA / f"quan_vien_thuat_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1117), "neck": (550, 562, 300, 520),
    "al": (195, 300, 290, 268, 650, 740, 875), "ar": (668, 566, 578, 592, 650, 780, 925),
    "sl": (292, 650), "sr": (575, 650), "hand": (240, 830),
    "hip_y": 905, "crotch_x": 435, "lx": (265, 605)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (460, 1126), "neck": (538, 552, 330, 600),
    "al": (205, 325, 305, 298, 640, 760, 860), "ar": (700, 548, 598, 626, 640, 800, 945),
    "sl": (292, 650), "sr": (592, 645), "hand": (655, 890),
    "hip_y": 932, "crotch_x": 452, "lx": (280, 630)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (470, 1118), "head": (440, 545),
    "head_poly": [(150, 20), (760, 20), (760, 580), (560, 575), (480, 545), (380, 530), (240, 530), (150, 530)],
    "sh": (380, 625), "hand": (400, 880),
    "arm_poly": [(300, 570), (455, 570), (455, 690), (420, 760), (452, 850), (452, 938), (348, 938), (328, 840),
                 (305, 760)],
    "hip_y": 950, "split_x": 470, "lb": (285, 470), "lf": (470, 660),
    "torso_fill": [[(300, 600), (450, 600), (450, 945), (300, 945)], [(330, 515), (560, 515), (560, 600), (330, 600)]],
}, H, WPN, W_H, W_GRIP, ST, slide=0)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
