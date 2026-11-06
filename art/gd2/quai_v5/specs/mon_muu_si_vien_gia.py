"""
Spec rig — mon_muu_si_vien_gia (Mưu sĩ Viên gia, H phép, vùng 5 cấp 110). Ảnh gốc work/rgba/muu_si_vien_gia_<dir>_rig.png
(nano down, pro up/side). Thẻ tre (sách) w_the_tre.png (nano). Đòn: niệm phép giơ tay (cast, mới) — 1–2 rút thẻ tre về ngực,
3 giơ lên, **4 giơ cao nhất (frame tung phép: gọi quân / hồi máu, fx_mon_hoi_mau do icon_vfx_b vẽ)**, 5 hạ.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import _n, anim_list  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_muu_si_vien_gia"
H = 96
WPN = str(RGBA / "w_the_tre.png")
W_H, W_GRIP = 0.26, 0.5
DT, ST = 0, 0
S = lambda d: str(RGBA / f"muu_si_vien_gia_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (425, 1105), "neck": (540, 590, 345, 420),
    "al": (215, 320, 300, 285, 590, 740, 862), "ar": (660, 520, 540, 555, 590, 760, 892),
    "sl": (320, 600), "sr": (530, 600), "hand": (248, 835),
    "hip_y": 900, "crotch_x": 430, "lx": (275, 605)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

UP = front("up", S("up"), {
    "feet": (460, 1110), "neck": (520, 545, 390, 540),
    "al": (225, 335, 310, 300, 590, 760, 878), "ar": (668, 540, 585, 598, 590, 780, 900),
    "sl": (340, 600), "sr": (560, 600), "hand": (632, 865),
    "hip_y": 905, "crotch_x": 455, "lx": (295, 605)}, H, WPN, W_H, W_GRIP, DT, wflip=False)

SIDE = side(S("side"), {
    "feet": (470, 1115), "head": (450, 560),
    "head_poly": [(150, 20), (760, 20), (760, 610), (620, 610), (550, 575), (480, 560), (400, 545), (340, 545),
                  (330, 570), (150, 570)],
    "sh": (390, 610), "hand": (400, 885),
    "arm_poly": [(330, 580), (440, 580), (450, 700), (440, 800), (445, 880), (440, 935), (355, 935), (290, 905),
                 (285, 800), (300, 700)],
    "hip_y": 950, "split_x": 470, "lb": (280, 470), "lf": (470, 660),
    "torso_fill": [[(300, 600), (450, 600), (450, 945), (300, 945)], [(380, 520), (560, 520), (560, 600), (380, 600)]],
}, H, WPN, W_H, W_GRIP, ST, wz=7)


def cast(f, n, role):
    """Niệm phép: thẻ tre giữ thẳng đứng, tay giơ cao dần, frame 4 cao nhất."""
    if role["dir"] == "side":
        arm = [0, -30, -60, -82, -96, -35][f]
        b = {"body": {"r": [0, 2, -2, -4, -6, 0][f], "y": [0, 0.5, -0.5, -1.5, -2.5, 0][f],
                      "sy": [1, 0.99, 1.01, 1.03, 1.05, 1][f]},
             "head": {"r": [0, 3, -2, -5, -8, 0][f]},
             "arm_n": {"r": arm}, "weapon": {"r": _n(-arm)},
             "arm_f": {"r": [0, -10, -30, -50, -60, -15][f]}}
        z = {"weapon": [7, 9, 9, 9, 9, 9][f], "arm_n": [6, 10, 10, 10, 10, 10][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    arm = [0, 30, 70, 110, 130, 40][f]
    b = {"body": {"y": [0, 0.5, -0.5, -1.5, -2.5, 0][f], "sy": [1, 0.99, 1.01, 1.03, 1.05, 1][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": -arm * o},
         role["other"]: {"r": [0, 5, 20, 45, 60, 10][f] * -o},
         "head": {"r": [0, 1, -1, -2, -3, 0][f] * o}}
    z = {"weapon": [2, 8, 8, 8, 8, 8][f], role["hold"]: [3, 9, 9, 9, 9, 9][f]} if role["dir"] == "down" else \
        {"weapon": [2, 2, 2, 2, 2, 2][f]}
    return {"bones": b, "z": z}


DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
