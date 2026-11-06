"""
Spec rig — mon_no_thu_lac_thanh (Nỏ thủ Lạc Thành, quân Ích Châu, H tầm xa, vùng 7 cấp 153). Ảnh gốc
work/rgba/no_thu_lac_thanh_<dir>_rig.png (nano down, pro up/side; side vẽ lại ref down+kv_side). Nỏ: w_no (quai_v3/v5)
đổi báng đỏ -> gỗ nâu (tools/recolor_w.py, 0 credit). Đòn: bắn nỏ (h_common.shoot), frame 4 = bắn (client sinh fx_mon_no).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, shoot  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_no_thu_lac_thanh"
H = 95
WPN = str(RGBA / "w_no_ich.png")
W_H, W_GRIP = 0.72, 0.62
DT, ST = -8, -30
S = lambda d: str(RGBA / f"no_thu_lac_thanh_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (440, 1113), "neck": (550, 565, 300, 580),
    "al": (205, 312, 287, 275, 630, 750, 862), "ar": (668, 573, 593, 607, 630, 770, 908),
    "sl": (290, 660), "sr": (575, 660), "hand": (237, 830),
    "hip_y": 900, "crotch_x": 440, "lx": (280, 593)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (455, 1107), "neck": (548, 565, 290, 610),
    "al": (225, 307, 290, 282, 630, 750, 862), "ar": (700, 598, 620, 633, 630, 770, 908),
    "sl": (300, 660), "sr": (610, 660), "hand": (660, 885),
    "hip_y": 905, "crotch_x": 447, "lx": (300, 600)}, H, WPN, W_H, W_GRIP, DT)
for _p in UP["parts"]:          # up: nỏ thõng sau tay phải -> nắm thấp hơn để không quá đáy chân
    if _p["name"] == "weapon":
        _p["grip_frac"] = 0.8

SIDE = side(S("side"), {
    "feet": (453, 1120), "head": (470, 500),
    "head_poly": [(100, 20), (800, 20), (800, 505), (600, 505), (520, 510), (330, 505), (100, 505)],
    "sh": (373, 560), "hand": (355, 800),
    "arm_poly": [(300, 520), (450, 520), (450, 640), (420, 700), (440, 780), (440, 860), (320, 860), (310, 780),
                 (300, 700)],
    "hip_y": 870, "split_x": 453, "lb": (290, 453), "lf": (453, 620),
    "torso_fill": [[(310, 520), (470, 520), (470, 875), (310, 875)], [(345, 440), (600, 440), (600, 520), (345, 520)]],
}, H, WPN, W_H, W_GRIP, ST)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(shoot)
ANIMS = {d: ANIM_LIST for d in DIRS}
