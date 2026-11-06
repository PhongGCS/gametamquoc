"""
Spec rig — mon_thuy_quan_kinh_chau (Thủy quân Kinh Châu hàng Tào, H, vùng 6 cấp 123). Ảnh gốc work/rgba/thuy_quan_kinh_chau_<dir>_rig.png
(nano down, pro up/side). Lao móc w_lao_moc (quai_v4, 0 credit). Đòn: đâm lao (h_common.thrust), frame 4 trúng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_thuy_quan_kinh_chau"
H = 95
WPN = str(RGBA / "w_lao_moc.png")
W_H, W_GRIP = 0.76, 0.7
DT, ST = -12, -35
S = lambda d: str(RGBA / f"thuy_quan_kinh_chau_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (425, 1110), "neck": (548, 560, 300, 650),
    "al": (195, 300, 268, 258, 620, 770, 870), "ar": (655, 540, 585, 590, 620, 770, 900),
    "sl": (290, 625), "sr": (545, 625), "hand": (230, 835),
    "hip_y": 900, "crotch_x": 425, "lx": (270, 590)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (460, 1135), "head": (440, 560),
    "head_poly": [(120, 20), (760, 20), (760, 575), (520, 575), (480, 565), (350, 565), (300, 600), (120, 600)],
    "sh": (395, 620), "hand": (400, 885),
    "arm_poly": [(330, 585), (445, 585), (445, 690), (415, 770), (445, 850), (445, 935), (355, 935), (345, 850),
                 (330, 770), (325, 700)],
    "hip_y": 900, "split_x": 465, "lb": (335, 465), "lf": (465, 625),
    "torso_fill": [[(320, 600), (450, 600), (450, 905), (320, 905)], [(345, 515), (560, 515), (560, 600), (345, 600)]],
}, H, WPN, W_H, W_GRIP, ST, slide=0)

UP = front("up", S("up"), {
    "feet": (450, 1115), "neck": (555, 565, 300, 560),
    "al": (212, 310, 300, 300, 630, 770, 850), "ar": (684, 548, 604, 625, 630, 780, 925),
    "sl": (300, 640), "sr": (575, 640), "hand": (650, 880),
    "hip_y": 900, "crotch_x": 444, "lx": (290, 600)}, H, WPN, W_H, W_GRIP, DT)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
