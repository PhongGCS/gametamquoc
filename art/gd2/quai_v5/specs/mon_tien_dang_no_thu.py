"""
Spec rig — mon_tien_dang_no_thu (Nỏ thủ Tiên Đăng, H tầm xa, vùng 5 cấp 93). Ảnh gốc work/rgba/tien_dang_no_thu_<dir>_rig.png
(nano down, pro up/side). Nỏ lớn: w_no.png của quai_v3 (gốc gear weapon_no_p3, 0 credit), phóng to 0.72.
Đòn: bắn nỏ (h_common.shoot), frame 4 = bắn (client sinh đạn fx_mon_no).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, shoot  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_tien_dang_no_thu"
H = 95
WPN = str(RGBA / "w_no.png")
W_H, W_GRIP = 0.72, 0.62
DT, ST = -8, -30
S = lambda d: str(RGBA / f"tien_dang_no_thu_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1110), "neck": (540, 556, 320, 545),
    "al": (205, 300, 272, 258, 655, 760, 868), "ar": (658, 548, 578, 588, 655, 770, 905),
    "sl": (290, 660), "sr": (570, 660), "hand": (232, 835),
    "hip_y": 905, "crotch_x": 425, "lx": (275, 590)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (450, 1112), "neck": (540, 556, 290, 600),
    "al": (215, 310, 298, 292, 650, 770, 888), "ar": (678, 552, 598, 622, 650, 780, 918),
    "sl": (300, 660), "sr": (580, 660), "hand": (650, 870),
    "hip_y": 920, "crotch_x": 445, "lx": (285, 605)}, H, WPN, W_H, W_GRIP, DT)
for _p in UP["parts"]:          # up: nỏ thõng sau tay phải chạm quá đáy chân -> nắm thấp hơn (nỏ cao lên)
    if _p["name"] == "weapon":
        _p["grip_frac"] = 0.8

SIDE = side(S("side"), {
    "feet": (430, 1138), "head": (420, 550),
    "head_poly": [(150, 20), (760, 20), (760, 570), (560, 560), (470, 545), (380, 545), (340, 520), (150, 520)],
    "sh": (390, 600), "hand": (395, 885),
    "arm_poly": [(340, 570), (450, 570), (450, 690), (420, 770), (440, 850), (440, 935), (350, 935), (345, 850),
                 (335, 760)],
    "hip_y": 920, "split_x": 430, "lb": (330, 430), "lf": (430, 540),
    "torso_fill": [[(320, 600), (450, 600), (450, 915), (320, 915)], [(340, 515), (560, 515), (560, 600), (340, 600)]],
}, H, WPN, W_H, W_GRIP, ST)

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(shoot)
ANIMS = {d: ANIM_LIST for d in DIRS}
