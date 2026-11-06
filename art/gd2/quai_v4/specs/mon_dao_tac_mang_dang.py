"""
Spec rig — mon_dao_tac_mang_dang (Đạo Tặc Mang Đãng, H nhanh/gầy, vùng 4 cấp 68). Ảnh gốc work/rgba/dao_tac_mang_dang_<dir>_rig.png
(nano down, pro up/side). Dao ngắn w_dao_ngan.png (nano). Đòn: đâm/chém dao nhanh (h_common.thrust, không trượt cán).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_dao_tac_mang_dang"
H = 92
WPN = str(RGBA / "w_dao_ngan.png")
W_H, W_GRIP = 0.34, 0.8
DT, ST = -10, -20
S = lambda d: str(RGBA / f"dao_tac_mang_dang_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1111), "neck": (552, 556, 300, 545),
    "al": (205, 315, 298, 278, 595, 720, 872), "ar": (655, 515, 548, 588, 590, 730, 900),
    "sl": (300, 612), "sr": (530, 605), "hand": (242, 825),
    "hip_y": 882, "crotch_x": 428, "lx": (280, 582)}, H, WPN, W_H, W_GRIP, DT)
DOWN["role"]["slide"] = 0

UP = front("up", S("up"), {
    "feet": (450, 1111), "neck": (548, 552, 330, 600),
    "al": (220, 332, 305, 296, 595, 730, 875), "ar": (680, 518, 568, 618, 590, 740, 902),
    "sl": (325, 612), "sr": (530, 605), "hand": (648, 860),
    "hip_y": 892, "crotch_x": 450, "lx": (282, 608)}, H, WPN, W_H, W_GRIP, DT)
UP["role"]["slide"] = 0

SIDE = side(S("side"), {
    "feet": (470, 1131), "head": (450, 545),
    "head_poly": [(100, 20), (800, 20), (800, 592), (600, 592), (500, 575), (440, 540), (380, 530), (300, 530),
                  (300, 645), (100, 645)],
    "sh": (380, 625), "hand": (400, 885),
    "arm_poly": [(328, 588), (425, 588), (420, 700), (398, 790), (442, 838), (446, 938), (358, 938), (343, 850),
                 (328, 760)],
    "hip_y": 900, "split_x": 465, "lb": (298, 465), "lf": (465, 658),
    "torso_fill": [[(328, 590), (442, 590), (442, 935), (328, 935)], [(380, 520), (600, 520), (600, 600), (380, 600)]],
}, H, WPN, W_H, W_GRIP, ST, slide=0)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
