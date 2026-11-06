"""
Spec rig — mon_dai_kich_si (Đại kích sĩ, H to con, vùng 5 cấp 99). Ảnh gốc work/rgba/dai_kich_si_<dir>_rig.png
(nano down, pro up/side). Đại kích 2 lưỡi w_dai_kich.png (nano). Đòn: quét rộng (h_common.chop). To hơn lính thường (H 102).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import _n, anim_list, chop  # noqa: E402
from h_auto import front, side  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_dai_kich_si"
H = 102
WPN = str(RGBA / "w_dai_kich.png")
W_H, W_GRIP = 0.74, 0.65
DT, ST = -12, -35
S = lambda d: str(RGBA / f"dai_kich_si_{d}_rig.png")  # noqa: E731

DOWN = front("down", S("down"), {
    "feet": (430, 1130), "neck": (525, 645, 265, 520),
    "al": (162, 270, 250, 238, 640, 760, 862), "ar": (722, 580, 612, 622, 640, 790, 948),
    "sl": (255, 640), "sr": (610, 640), "hand": (205, 830),
    "hip_y": 955, "crotch_x": 435, "lx": (255, 600)}, H, WPN, W_H, W_GRIP, DT)

UP = front("up", S("up"), {
    "feet": (455, 1135), "neck": (545, 575, 250, 640),
    "al": (152, 290, 255, 245, 630, 770, 885), "ar": (745, 520, 640, 652, 620, 800, 952),
    "sl": (260, 640), "sr": (620, 640), "hand": (700, 905),
    "hip_y": 990, "crotch_x": 440, "lx": (275, 630)}, H, WPN, W_H, W_GRIP, DT)
for _p in UP["parts"]:          # up: kích thõng sau tay phải quá đáy chân -> nắm thấp hơn
    if _p["name"] == "weapon":
        _p["grip_frac"] = 0.78

SIDE = side(S("side"), {
    "feet": (450, 1105), "head": (470, 520),
    "head_poly": [(150, 20), (760, 20), (760, 520), (640, 520), (600, 540), (470, 545), (440, 450), (330, 420),
                  (150, 420)],
    "sh": (300, 560), "hand": (285, 860),
    "arm_poly": [(165, 600), (250, 470), (350, 440), (400, 500), (390, 620), (345, 720), (345, 820), (350, 910),
                 (220, 910), (215, 830), (185, 760), (165, 700)],
    "hip_y": 960, "split_x": 430, "lb": (220, 430), "lf": (430, 690),
    "torso_fill": [[(330, 520), (470, 520), (470, 950), (330, 950)]],
}, H, WPN, W_H, W_GRIP, ST, die_lift=48)



def sweep(f, n, role):
    """chop của h_common, side: giơ kích dựng đứng hơn ở frame 1–2 (kích dài, không chạm mép trái)."""
    fr = chop(f, n, role)
    if role["dir"] == "side" and f in (1, 2):
        arm, world = [None, 95, 108][f], [None, 8, 10][f]
        fr["bones"]["arm_n"]["r"] = arm
        fr["bones"]["weapon"]["r"] = _n(world - arm - role.get("tilt", 0))
        fr["bones"]["body"]["x"] = [0, 1, 1.5][f]
        fr["bones"]["root"] = {"x": [0, 3, 5][f]}
    if f in (1, 2):                              # kích giơ cao: rút ngắn phối cảnh (không chạm mép)
        fr["bones"]["weapon"]["sy"] = 0.8
    if role["dir"] == "up" and f in (3, 4, 5):    # up: quét xuống xa camera -> rút ngắn (không chạm mép dưới)
        fr["bones"]["weapon"]["sy"] = 0.72
    return fr


DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(sweep)
ANIMS = {d: ANIM_LIST for d in DIRS}
