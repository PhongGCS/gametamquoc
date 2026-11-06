"""
Spec rig — mon_hoa_cong_o_sao (Lính giữ kho Ô Sào, H ném lửa, vùng 5 cấp 107). Ảnh gốc work/rgba/hoa_cong_o_sao_<dir>_rig.png
(nano down — khăn đầu tô lại nâu bằng tools/fix_headband.py; pro up/side). Bình dầu cháy w_binh_dau.png (nano).
Đòn: ném qua vai (h_common.chop sửa) — frame 4 = THẢ BÌNH: bình trong tay ẩn frame 4–5; đạn dùng fx_mon_lua_nem có sẵn.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_hoa_cong_o_sao"
H = 94
WPN = str(RGBA / "w_binh_dau.png")
W_H, W_GRIP = 0.24, 0.62
DT, ST = 0, 0
S = lambda d: str(RGBA / f"hoa_cong_o_sao_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1110), "neck": (540, 552, 320, 540),
    "al": (205, 295, 262, 255, 650, 760, 865), "ar": (668, 560, 588, 596, 650, 770, 898),
    "sl": (285, 660), "sr": (575, 660), "hand": (232, 830),
    "hip_y": 920, "crotch_x": 435, "lx": (280, 600)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

UP = front("up", S("up"), {
    "feet": (455, 1115), "neck": (530, 545, 320, 600),
    "al": (225, 300, 290, 298, 650, 770, 865), "ar": (692, 590, 625, 640, 650, 780, 898),
    "sl": (300, 660), "sr": (600, 660), "hand": (665, 860),
    "hip_y": 925, "crotch_x": 450, "lx": (295, 605)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

SIDE = side(S("side"), {
    "feet": (470, 1110), "head": (440, 550),
    "head_poly": [(150, 20), (760, 20), (760, 570), (560, 565), (470, 545), (380, 540), (275, 600), (150, 600)],
    "sh": (380, 610), "hand": (395, 880),
    "arm_poly": [(325, 580), (450, 580), (455, 690), (420, 760), (445, 850), (445, 930), (355, 930), (345, 850),
                 (330, 760), (318, 700)],
    "hip_y": 930, "split_x": 450, "lb": (290, 450), "lf": (450, 650),
    "torso_fill": [[(320, 600), (450, 600), (450, 925), (320, 925)], [(340, 515), (560, 515), (560, 600), (340, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)


def throw(f, n, role):
    fr = chop(f, n, role)
    if f >= 4:                                   # đã ném bình
        fr["bones"].setdefault("weapon", {}).update({"sx": 0.02, "sy": 0.02})
    return fr


DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(throw)
ANIMS = {d: ANIM_LIST for d in DIRS}
