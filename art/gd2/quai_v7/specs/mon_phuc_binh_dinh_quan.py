"""
Spec rig — mon_phuc_binh_dinh_quan (Phục binh Định Quân Sơn, H đánh lén, vùng 7 cấp 169; áo ngụy trang cỏ lá, ẩn thân do game dùng fx_mon_khoi). Ảnh gốc
work/rgba/ich_chau_binh_<dir>_rig.png (nano down, pro up/side). Đao ngắn w_dao_ngan (quai_v4/v6, 0 credit).
Đòn: bổ đao (h_common.chop), frame 4 trúng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_phuc_binh_dinh_quan"
H = 96
WPN = str(RGBA / "w_dao_ngan.png")
W_H, W_GRIP = 0.42, 0.8
DT, ST = -10, -25
S = lambda d: str(RGBA / f"phuc_binh_dinh_quan_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (440, 1120), "neck": (585, 600, 260, 600),
    "al": (200, 300, 287, 275, 630, 760, 870), "ar": (668, 575, 593, 605, 630, 770, 922),
    "sl": (290, 660), "sr": (580, 660), "hand": (240, 835),
    "hip_y": 920, "crotch_x": 440, "lx": (287, 590)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (455, 1140), "head": (447, 565),
    "head_poly": [(100, 20), (800, 20), (800, 575), (620, 575), (500, 565), (420, 565), (330, 590), (100, 590)],
    "sh": (385, 620), "hand": (390, 885),
    "arm_poly": [(300, 580), (450, 580), (450, 700), (430, 770), (460, 850), (460, 940), (340, 940), (330, 850),
                 (300, 770)],
    "hip_y": 915, "split_x": 447, "lb": (330, 447), "lf": (447, 560),
    "torso_fill": [[(310, 600), (470, 600), (470, 920), (310, 920)], [(345, 515), (600, 515), (600, 600), (345, 600)]],
}, H, WPN, W_H, W_GRIP, ST)

UP = front("up", S("up"), {
    "feet": (447, 1140), "neck": (590, 600, 260, 640),
    "al": (205, 295, 280, 270, 630, 760, 875), "ar": (705, 600, 620, 628, 630, 770, 922),
    "sl": (300, 660), "sr": (615, 660), "hand": (660, 885),
    "hip_y": 920, "crotch_x": 440, "lx": (300, 607)}, H, WPN, W_H, W_GRIP, DT)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
