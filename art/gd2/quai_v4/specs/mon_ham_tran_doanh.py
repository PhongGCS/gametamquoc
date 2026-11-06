"""
Spec rig — mon_ham_tran_doanh (Hãm Trận Doanh, H giáp nặng + khiên lớn, vùng 4 cấp 77). Ảnh gốc work/rgba/ham_tran_doanh_<dir>_rig.png
(nano down, pro up/side). Đao ngắn w_dao_ngan.png (dùng chung với đạo tặc, to hơn) + khiên w_khien.png (nano; side = bản ép ngang 42%).
Khiên gắn tay trái: down = tay phải ảnh (trước thân), up = tay trái ảnh (sau thân, tối), side = tay xa (trước bụng).
Đòn: chém (h_common.chop).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_ham_tran_doanh"
H = 98
WPN = str(RGBA / "w_dao_ngan.png")
SH = str(RGBA / "w_khien.png")
W_H, W_GRIP = 0.42, 0.8
DT, ST = -10, -25
S = lambda d: str(RGBA / f"ham_tran_doanh_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (410, 1146), "neck": (556, 568, 250, 520),
    "al": (178, 262, 250, 240, 625, 760, 878), "ar": (692, 562, 592, 615, 625, 760, 945),
    "sl": (240, 640), "sr": (585, 640), "hand": (212, 850),
    "hip_y": 975, "crotch_x": 410, "lx": (240, 600)}, H, WPN, W_H, W_GRIP, DT,
    extra=[{"name": "shield", "bone": "shield", "z": 6, "image": SH, "height_frac": 0.36, "grip_frac": 0.5}],
    extra_bones={"shield": ("arm_r", (600, 800))})

UP = front("up", S("up"), {
    "feet": (450, 1148), "neck": (575, 588, 280, 600),
    "al": (172, 282, 268, 250, 640, 780, 905), "ar": (718, 598, 618, 645, 640, 780, 945),
    "sl": (260, 660), "sr": (620, 650), "hand": (678, 900),
    "hip_y": 975, "crotch_x": 430, "lx": (280, 625)}, H, WPN, W_H, W_GRIP, DT,
    extra=[{"name": "shield", "bone": "shield", "z": 0, "image": SH, "height_frac": 0.36, "grip_frac": 0.5,
            "darken": 0.6}],
    extra_bones={"shield": ("arm_l", (250, 800))})

SIDE = side(S("side"), {
    "feet": (440, 1148), "head": (450, 540),
    "head_poly": [(100, 20), (800, 20), (800, 575), (600, 575), (500, 545), (470, 530), (400, 520), (330, 525),
                  (300, 550), (100, 550)],
    "sh": (380, 600), "hand": (405, 880),
    "arm_poly": [(285, 520), (475, 520), (475, 720), (440, 740), (448, 850), (448, 925), (350, 925), (320, 800),
                 (285, 720)],
    "hip_y": 990, "split_x": 440, "lb": (330, 440), "lf": (440, 560),
    "lb_poly": [(330, 990), (440, 990), (440, 1060), (480, 1080), (480, 1155), (330, 1155)],
    "lf_poly": [(440, 990), (560, 990), (560, 1090), (480, 1080), (440, 1060)],
    "torso_fill": [[(285, 600), (475, 600), (475, 930), (285, 930)], [(330, 500), (620, 500), (620, 580), (330, 580)]],
}, H, WPN, W_H, W_GRIP, ST,
    extra=[{"name": "shield", "bone": "shield", "z": 5, "image": str(RGBA / "w_khien_side.png"), "height_frac": 0.4,
            "grip_frac": 0.5}],
    extra_bones={"shield": ("arm_f", (560, 780))})

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
