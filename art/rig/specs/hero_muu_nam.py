"""
Spec rig — hero_muu_nam (Quân Sư nam, quạt lông). Toạ độ theo ảnh gốc đã tách nền
(art/buoc2/work/rgba/muu_nam_<dir>_rig_v1.png, 896×1200). Animation chung: art/rig/anims_common.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anims_common import anim_list  # noqa: E402

A = Path(__file__).resolve().parents[2]
RGBA = A / "buoc2/work/rgba"
FAN = str(RGBA / "feather_fan_v1.png")
PICK = str(RGBA / "pickaxe_v1.png")
CODE = "hero_muu_nam"
FAN_H, FAN_GRIP = 0.30, 0.88

# Ống tay áo rộng: cắt dọc theo đường nối tay áo với thân áo; tay nằm SAU thân áo
_ARM_L = [(280, 600), (342, 612), (346, 640), (340, 735), (318, 772), (302, 852), (262, 905), (165, 905),
          (165, 755), (255, 625)]
_ARM_R = [(936 - x, y) for x, y in _ARM_L]
_FILL_L = [(298, 588), (352, 598), (350, 700), (298, 700)]
_FILL_R = [(936 - x, y) for x, y in _FILL_L]


def _front_back(src, feet_x, bottom, hold, hand, flip_w=False):
    return {
        "src": src,
        "feet_x": feet_x,
        "bones": {
            "root": (None, (feet_x, bottom)),
            "body": ("root", (468, 985)),
            "head": ("body", (468, 560)),
            "arm_l": ("body", (320, 642)),
            "arm_r": ("body", (616, 642)),
            "weapon": (hold, hand),
            "tool": (hold, hand),
            "leg_l": ("root", (368, 985)),
            "leg_r": ("root", (568, 985)),
        },
        "parts": [
            {"name": "head", "bone": "head", "z": 7,
             "poly": [(130, 20), (810, 20), (810, 540), (570, 545), (540, 566), (400, 566), (370, 545),
                      (130, 540)]},
            {"name": "arm_l", "bone": "arm_l", "z": 3, "poly": _ARM_L,
             "fills": [{"poly": _FILL_L, "sample": (300, 705)}]},
            {"name": "arm_r", "bone": "arm_r", "z": 3, "poly": _ARM_R,
             "fills": [{"poly": _FILL_R, "sample": (636, 705)}]},
            {"name": "leg_l", "bone": "leg_l", "z": 1,
             "poly": [(298, 1022), (432, 1022), (432, 1120), (298, 1120)],
             "fills": [{"poly": [(330, 985), (405, 985), (405, 1026), (330, 1026)], "sample": (368, 1045)}]},
            {"name": "leg_r", "bone": "leg_r", "z": 1,
             "poly": [(506, 1022), (642, 1022), (642, 1120), (506, 1120)],
             "fills": [{"poly": [(530, 985), (605, 985), (605, 1026), (530, 1026)], "sample": (568, 1045)}]},
            {"name": "torso", "bone": "body", "z": 5, "poly": None,
             "fills": [{"poly": [(400, 520), (540, 520), (540, 582), (400, 582)], "sample": (468, 592)}]},
            {"name": "weapon", "bone": "weapon", "z": 4, "image": FAN, "height_frac": FAN_H,
             "grip_frac": FAN_GRIP, "flip": flip_w},
            {"name": "tool", "bone": "tool", "z": 8, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
             "visible": False, "flip": flip_w},
        ],
    }


DOWN = _front_back(str(RGBA / "muu_nam_down_rig_v1.png"), 468, 1105, "arm_l", (228, 852))
DOWN["role"] = {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")}

UP = _front_back(str(RGBA / "muu_nam_up_rig_v1.png"), 468, 1093, "arm_r", (708, 852), flip_w=True)
UP["parts"][0]["poly"] = [(130, 20), (810, 20), (810, 552), (130, 552)]
UP["parts"][5]["fills"] = [{"poly": [(400, 530), (540, 530), (540, 585), (400, 585)], "sample": (468, 600)}]
UP["role"] = {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")}

SIDE = {
    "src": str(RGBA / "muu_nam_side_rig_v1.png"),
    "feet_x": 480,
    "bones": {
        "root": (None, (480, 1109)),
        "body": ("root", (478, 985)),
        "head": ("body", (470, 555)),
        "arm_f": ("body", (330, 650)),
        "arm_n": ("body", (590, 650)),
        "weapon": ("arm_n", (655, 872)),
        "tool": ("arm_n", (655, 872)),
        "leg_b": ("root", (365, 985)),
        "leg_f": ("root", (590, 985)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(150, 20), (790, 20), (790, 545), (560, 548), (520, 562), (450, 558), (380, 532),
                  (150, 532)]},
        {"name": "arm_f", "bone": "arm_f", "z": 2,
         "poly": [(330, 600), (372, 640), (366, 742), (332, 800), (302, 885), (180, 885), (180, 760),
                  (288, 612)],
         "fills": [{"poly": [(298, 588), (372, 590), (372, 700), (298, 700)], "sample": (330, 705)}]},
        {"name": "arm_n", "bone": "arm_n", "z": 4,
         "poly": [(580, 600), (558, 640), (564, 742), (598, 800), (618, 885), (705, 885), (705, 760),
                  (622, 618)],
         "fills": [{"poly": [(556, 588), (622, 588), (622, 700), (556, 700)], "sample": (602, 705)}]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(298, 1030), (428, 1030), (428, 1118), (298, 1118)],
         "fills": [{"poly": [(330, 985), (400, 985), (400, 1034), (330, 1034)], "sample": (365, 1045)}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(528, 1030), (662, 1030), (662, 1118), (528, 1118)],
         "fills": [{"poly": [(555, 985), (625, 985), (625, 1034), (555, 1034)], "sample": (590, 1048)}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(400, 520), (540, 520), (540, 585), (400, 585)], "sample": (465, 600)}]},
        {"name": "weapon", "bone": "weapon", "z": 5, "image": FAN, "height_frac": FAN_H, "grip_frac": FAN_GRIP},
        {"name": "tool", "bone": "tool", "z": 9, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "die_lift": 30},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}

# Màu cho cặp chân ngồi khi cưỡi (hình dáng dùng chung: rig_build.RIDE_LEG_SHAPES)
RIDE_COLORS = {"pants": "#EFE8D8", "boot": "#6E6A62"}    # quần trắng ngà, giày vải xám


def attack(f, n, role):
    # Phù Chú: vung quạt ra sau (1-2) → hất tới (3) → TRÚNG (4: tay + quạt duỗi hết về phía mục tiêu) → thu (5)
    if role["dir"] == "side":
        arm = [0, 40, 70, -25, -55, -20][f]
        world = [0, -20, -40, 35, 60, 25][f]
        b = {"arm_n": {"r": arm}, "weapon": {"r": world - arm},
             "arm_f": {"r": [0, 15, 25, -5, -20, -5][f]},
             "body": {"r": [0, -3, -5, 3, 6, 2][f], "sy": [1, 0.98, 0.96, 1.02, 1.04, 1][f]},
             "head": {"r": [0, -2, -3, 2, 3, 1][f]}}
        return {"bones": b, "z": {"weapon": [5, 5, 5, 9, 9, 9][f], "arm_n": [4, 4, 4, 8, 8, 8][f]}}
    o = role["out"]
    arm = [0, 40, 70, 10, -35, -10][f]
    fan = [0, -30, -60, 20, 60, 20][f]
    b = {role["hold"]: {"r": arm * o}, "weapon": {"r": fan * o},
         role["other"]: {"r": -[0, 8, 12, 4, -6, 0][f] * o},
         "body": {"r": [0, -3, -5, 3, 6, 2][f] * o, "sy": [1, 0.98, 0.96, 1.02, 1.04, 1][f]},
         "head": {"r": [0, -2, -3, 2, 3, 1][f] * o}}
    z = {"weapon": [4, 4, 4, 8, 8, 8][f], role["hold"]: [3, 3, 3, 9, 9, 9][f]} if role["dir"] == "down" else {}
    return {"bones": b, "z": z}


def cast(f, n, role):
    # Giơ quạt và tay kia lên cao, thân vươn (game thêm phù chú vàng bay quanh — VFX riêng)
    if role["dir"] == "side":
        arm = [0, -60, -120, -135, -120, -50][f]
        b = {"arm_n": {"r": arm}, "weapon": {"r": -arm * 0.9},
             "arm_f": {"r": [0, -40, -90, -100, -90, -30][f]},
             "body": {"y": [0, -1, -2, -3, -2, -1][f], "sy": [1, 1.02, 1.04, 1.05, 1.04, 1.01][f]},
             "head": {"r": [0, -3, -6, -7, -6, -2][f]}}
        return {"bones": b, "z": {"weapon": [5, 9, 9, 9, 9, 5][f], "arm_n": [4, 8, 8, 8, 8, 4][f]}}
    o = role["out"]
    arm = [0, 60, 110, 120, 110, 45][f]
    b = {role["hold"]: {"r": arm * o}, "weapon": {"r": -arm * o * 0.9},
         role["other"]: {"r": -[0, 40, 90, 100, 90, 35][f] * o},
         "body": {"y": [0, -1, -2, -3, -2, -1][f], "sy": [1, 1.02, 1.04, 1.05, 1.04, 1.01][f]},
         "head": {"y": [0, -0.5, -1, -1, -1, 0][f]}}
    return {"bones": b}


ANIM_LIST = anim_list(attack, cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
