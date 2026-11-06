"""
Spec rig — mon_ich_chau_binh (Ích Châu binh của Lưu Chương, H cận chiến, vùng 7 cấp 150). Ảnh gốc
work/rgba/ich_chau_binh_<dir>_rig.png (nano down, pro up/side). Đao ngắn w_dao_ngan (quai_v4/v6, 0 credit).
Đòn: bổ đao (h_common.chop), frame 4 trúng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_ich_chau_binh"
H = 96
WPN = str(RGBA / "w_dao_ngan.png")
W_H, W_GRIP = 0.42, 0.8
DT, ST = -10, -25
S = lambda d: str(RGBA / f"ich_chau_binh_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (440, 1105), "neck": (548, 565, 300, 580),
    "al": (200, 300, 278, 275, 630, 760, 875), "ar": (672, 560, 590, 595, 630, 770, 908),
    "sl": (290, 660), "sr": (575, 660), "hand": (235, 830),
    "hip_y": 900, "crotch_x": 440, "lx": (280, 595)}, H, WPN, W_H, W_GRIP, DT)

SIDE = side(S("side"), {
    "feet": (460, 1125), "head": (440, 565),
    "head_poly": [(120, 20), (790, 20), (790, 580), (600, 580), (480, 565), (400, 550), (330, 530), (120, 530)],
    "sh": (390, 620), "hand": (400, 880),
    "arm_poly": [(300, 580), (455, 580), (455, 690), (430, 770), (465, 850), (465, 935), (345, 935), (340, 850),
                 (315, 770), (300, 700)],
    "hip_y": 915, "split_x": 452, "lb": (300, 452), "lf": (452, 640),
    "torso_fill": [[(310, 600), (470, 600), (470, 920), (310, 920)], [(345, 515), (600, 515), (600, 600), (345, 600)]],
}, H, WPN, W_H, W_GRIP, ST)

UP = front("up", S("up"), {
    "feet": (455, 1108), "neck": (535, 560, 290, 610),
    "al": (235, 315, 300, 298, 630, 760, 860), "ar": (690, 590, 615, 628, 630, 770, 925),
    "sl": (300, 660), "sr": (610, 660), "hand": (655, 890),
    "hip_y": 905, "crotch_x": 440, "lx": (300, 592)}, H, WPN, W_H, W_GRIP, DT)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
