"""
Spec rig — mon_nguy_binh_han_trung (Ngụy binh Hán Trung, H cận chiến đội hình, vùng 7 cấp 166). Ảnh gốc
work/rgba/nguy_binh_han_trung_<dir>_rig.png (nano down, pro up/side). Giáo w_thuong_nguy + khiên w_khien_nguy(_side):
vũ khí có sẵn (quai_v4) đổi phần đỏ sang lam đen / đen (tools/recolor_w.py, 0 credit).
Khiên tay trái: down = tay phải ảnh (trước thân), up = tay trái ảnh (sau thân, tối), side = tay xa (trước bụng).
Đòn: đâm giáo (h_common.thrust), frame 4 trúng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_nguy_binh_han_trung"
H = 98
WPN = str(RGBA / "w_thuong_nguy.png")
SH = str(RGBA / "w_khien_nguy.png")
W_H, W_GRIP = 0.76, 0.7
DT, ST = -12, -35
S = lambda d: str(RGBA / f"nguy_binh_han_trung_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (440, 1117), "neck": (550, 570, 290, 590),
    "al": (205, 305, 285, 280, 630, 750, 875), "ar": (662, 560, 585, 592, 630, 770, 908),
    "sl": (290, 660), "sr": (575, 660), "hand": (235, 830),
    "hip_y": 900, "crotch_x": 440, "lx": (275, 600)}, H, WPN, W_H, W_GRIP, DT,
    extra=[{"name": "shield", "bone": "shield", "z": 6, "image": SH, "height_frac": 0.36, "grip_frac": 0.5}],
    extra_bones={"shield": ("arm_r", (615, 820))})

SIDE = side(S("side"), {
    "feet": (440, 1140), "head": (447, 560),
    "head_poly": [(120, 20), (800, 20), (800, 575), (620, 575), (500, 560), (420, 560), (340, 590), (120, 590)],
    "sh": (390, 630), "hand": (405, 885),
    "arm_poly": [(305, 600), (450, 600), (450, 700), (430, 770), (460, 850), (460, 940), (345, 940), (340, 850),
                 (310, 770), (300, 700)],
    "hip_y": 920, "split_x": 447, "lb": (330, 447), "lf": (447, 560),
    "torso_fill": [[(310, 600), (470, 600), (470, 925), (310, 925)], [(345, 515), (600, 515), (600, 600), (345, 600)]],
}, H, WPN, W_H, W_GRIP, ST,
    extra=[{"name": "shield", "bone": "shield", "z": 5, "image": str(RGBA / "w_khien_nguy_side.png"),
            "height_frac": 0.4, "grip_frac": 0.5}],
    extra_bones={"shield": ("arm_f", (545, 780))})

UP = front("up", S("up"), {
    "feet": (453, 1120), "neck": (578, 592, 280, 620),
    "al": (225, 313, 295, 290, 630, 750, 870), "ar": (695, 593, 620, 633, 630, 770, 922),
    "sl": (305, 660), "sr": (610, 660), "hand": (660, 887),
    "hip_y": 905, "crotch_x": 440, "lx": (300, 593)}, H, WPN, W_H, W_GRIP, DT,
    extra=[{"name": "shield", "bone": "shield", "z": 0, "image": SH, "height_frac": 0.36, "grip_frac": 0.5,
            "darken": 0.6}],
    extra_bones={"shield": ("arm_l", (255, 820))})

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
