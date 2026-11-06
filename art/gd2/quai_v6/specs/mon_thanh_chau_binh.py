"""
Spec rig — mon_thanh_chau_binh (Thanh Châu binh của Tào, H cận chiến, vùng 6 cấp 120). Ảnh gốc work/rgba/thanh_chau_binh_<dir>_rig.png
(nano down, pro up/side). Đao ngắn w_dao_ngan (quai_v4, 0 credit). Đòn: bổ đao (h_common.chop), frame 4 trúng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_thanh_chau_binh"
H = 97
WPN = str(RGBA / "w_dao_ngan.png")
W_H, W_GRIP = 0.42, 0.8
DT, ST = -10, -25
S = lambda d: str(RGBA / f"thanh_chau_binh_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1110), "neck": (540, 560, 320, 520),
    "al": (200, 305, 268, 262, 640, 770, 870), "ar": (655, 545, 585, 590, 640, 770, 900),
    "sl": (285, 660), "sr": (575, 660), "hand": (232, 835),
    "hip_y": 905, "crotch_x": 430, "lx": (275, 590)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (440, 1140), "head": (420, 560),
    "head_poly": [(120, 20), (760, 20), (760, 575), (470, 575), (420, 560), (345, 560), (345, 600), (120, 600)],
    "sh": (380, 620), "hand": (395, 880),
    "arm_poly": [(305, 590), (450, 590), (450, 690), (415, 770), (440, 850), (440, 935), (355, 935), (345, 850),
                 (320, 770), (300, 700)],
    "hip_y": 910, "split_x": 430, "lb": (330, 430), "lf": (430, 540),
    "torso_fill": [[(320, 600), (450, 600), (450, 915), (320, 915)], [(345, 515), (560, 515), (560, 600), (345, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)

UP = front("up", S("up"), {
    "feet": (460, 1120), "neck": (570, 580, 300, 600),
    "al": (225, 320, 300, 298, 650, 770, 870), "ar": (695, 580, 620, 625, 650, 780, 920),
    "sl": (300, 660), "sr": (600, 660), "hand": (660, 870),
    "hip_y": 915, "crotch_x": 455, "lx": (300, 610)}, H, WPN, W_H, W_GRIP, DT)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
