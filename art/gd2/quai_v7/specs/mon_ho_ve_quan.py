"""
Spec rig — mon_ho_ve_quan (Hổ Vệ quân của Tào, H giáp nặng to con, vùng 7 cấp 175). Ảnh gốc work/rgba/ho_ve_quan_<dir>_rig.png
(nano down, pro up/side). Đại đao w_dai_dao (quai_v3b/v5b, 0 credit). Đòn: bổ đao (h_common.chop), frame 4 trúng.
Giáp vai to -> head_poly tự viết để không cắt dính giáp vai vào đầu.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_ho_ve_quan"
H = 102
WPN = str(RGBA / "w_dai_dao.png")
W_H, W_GRIP = 0.56, 0.68
DT, ST = -10, -25
S = lambda d: str(RGBA / f"ho_ve_quan_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (420, 1147), "neck": (515, 585, 300, 545),
    "head_poly": [(100, 0), (750, 0), (750, 505), (560, 515), (545, 585), (330, 585), (300, 515), (100, 505)],
    "al": (158, 330, 262, 250, 535, 750, 875), "ar": (708, 553, 605, 600, 535, 770, 920),
    "sl": (270, 600), "sr": (600, 600), "hand": (205, 830),
    "hip_y": 975, "crotch_x": 413, "lx": (220, 600)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (467, 1140), "head": (480, 573),
    "head_poly": [(150, 0), (800, 0), (800, 600), (620, 600), (560, 590), (480, 560), (430, 545), (150, 545)],
    "sh": (393, 613), "hand": (400, 887),
    "arm_poly": [(290, 545), (490, 545), (490, 700), (440, 760), (470, 850), (470, 940), (345, 940), (330, 850),
                 (300, 760), (290, 700)],
    "hip_y": 960, "split_x": 467, "lb": (300, 467), "lf": (467, 660),
    "torso_fill": [[(300, 600), (490, 600), (490, 965), (300, 965)], [(345, 515), (600, 515), (600, 600), (345, 600)]],
}, H, WPN, W_H, W_GRIP, ST)

UP = front("up", S("up"), {
    "feet": (445, 1153), "neck": (505, 545, 300, 620),
    "head_poly": [(100, 0), (800, 0), (800, 500), (640, 505), (620, 545), (300, 545), (260, 505), (100, 500)],
    "al": (150, 320, 250, 235, 535, 750, 895), "ar": (728, 520, 618, 630, 535, 770, 920),
    "sl": (250, 600), "sr": (630, 600), "hand": (687, 880),
    "hip_y": 975, "crotch_x": 433, "lx": (260, 620)}, H, WPN, W_H, W_GRIP, DT)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
