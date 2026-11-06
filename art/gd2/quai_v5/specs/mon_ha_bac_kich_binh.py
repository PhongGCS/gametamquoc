"""
Spec rig — mon_ha_bac_kich_binh (Kích binh Hà Bắc, H, vùng 5 cấp 90). Ảnh gốc work/rgba/ha_bac_kich_binh_<dir>_rig.png
(nano down, pro up/side). Kích w_kich.png (nano). Đòn: đâm kích (h_common.thrust).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_ha_bac_kich_binh"
H = 96
WPN = str(RGBA / "w_kich.png")
W_H, W_GRIP = 0.72, 0.68
DT, ST = -12, -35
S = lambda d: str(RGBA / f"ha_bac_kich_binh_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (435, 1110), "neck": (548, 562, 330, 530),
    "al": (200, 315, 285, 268, 645, 745, 870), "ar": (672, 545, 580, 592, 645, 760, 900),
    "sl": (295, 650), "sr": (565, 650), "hand": (235, 830),
    "hip_y": 905, "crotch_x": 435, "lx": (275, 600)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (465, 1118), "neck": (545, 580, 290, 640),
    "al": (228, 335, 305, 298, 640, 760, 880), "ar": (705, 548, 598, 635, 640, 780, 905),
    "sl": (300, 650), "sr": (595, 650), "hand": (668, 865),
    "hip_y": 925, "crotch_x": 455, "lx": (300, 625)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (470, 1110), "head": (450, 555),
    "head_poly": [(150, 20), (760, 20), (760, 575), (560, 570), (470, 545), (380, 540), (280, 560), (150, 560)],
    "sh": (390, 625), "hand": (405, 880),
    "arm_poly": [(320, 575), (450, 575), (450, 690), (430, 760), (450, 850), (450, 935), (365, 935), (330, 850),
                 (315, 760)],
    "hip_y": 930, "split_x": 450, "lb": (290, 450), "lf": (450, 650),
    "torso_fill": [[(320, 600), (450, 600), (450, 930), (320, 930)], [(340, 520), (560, 520), (560, 600), (340, 600)]],
}, H, WPN, W_H, W_GRIP, ST, slide=0)

DIRS = {"down": DOWN, "side": SIDE}
if UP:
    DIRS["up"] = UP
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
