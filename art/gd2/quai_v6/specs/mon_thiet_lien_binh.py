"""
Spec rig — mon_thiet_lien_binh (Thiết liên binh — lính chiến thuyền xích liền của Tào, H giáp xích nặng, vùng 6 cấp 132).
Ảnh gốc work/rgba/thiet_lien_binh_<dir>_rig.png (nano down, pro up/side). Rìu w_axe (quai_v3, 0 credit), H 100 (to con).
Đòn: bổ rìu (h_common.chop), frame 4 trúng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_thiet_lien_binh"
H = 100
WPN = str(RGBA / "w_axe.png")
W_H, W_GRIP = 0.46, 0.8
DT, ST = -10, -30
S = lambda d: str(RGBA / f"thiet_lien_binh_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1120), "neck": (560, 600, 300, 500),
    "al": (198, 300, 280, 262, 640, 770, 870), "ar": (668, 560, 600, 598, 640, 770, 910),
    "sl": (275, 650), "sr": (590, 650), "hand": (232, 835),
    "hip_y": 935, "crotch_x": 425, "lx": (290, 590)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (470, 1140), "head": (430, 560),
    "head_poly": [(150, 20), (760, 20), (760, 640), (620, 640), (470, 622), (462, 560), (150, 560)],
    "sh": (370, 620), "hand": (400, 880),
    "arm_poly": [(300, 580), (430, 580), (430, 700), (415, 770), (450, 850), (450, 930), (350, 930), (340, 850),
                 (310, 770), (295, 700)],
    "hip_y": 935, "split_x": 450, "lb": (270, 450), "lf": (450, 690),
    "torso_fill": [[(300, 600), (460, 600), (460, 935), (300, 935)], [(330, 515), (560, 515), (560, 600), (330, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)

UP = front("up", S("up"), {
    "feet": (460, 1125), "neck": (600, 625, 290, 600),
    "al": (203, 300, 290, 282, 650, 770, 855), "ar": (700, 590, 630, 640, 650, 780, 945),
    "sl": (290, 670), "sr": (610, 670), "hand": (670, 895),
    "hip_y": 950, "crotch_x": 460, "lx": (300, 610)}, H, WPN, W_H, W_GRIP, DT)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
