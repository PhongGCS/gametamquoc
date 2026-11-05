"""
Spec rig — hero_chien_nu (Mãnh Tướng nữ). Cùng hệ với hero_chien_nam: cùng màu hệ, cùng loại vũ khí
(đại đao, bản nhỏ hơn — YEU_CAU_SPRITE §1 cho phép), cùng animation attack/cast (import từ spec nam).
Toạ độ theo ảnh gốc đã tách nền: art/buoc2/work/rgba/chien_nu_<dir>_rig_v*.png (896×1200).
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from anims_common import anim_list  # noqa: E402

_s = importlib.util.spec_from_file_location("hero_chien_nam", HERE / "hero_chien_nam.py")
_nam = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_nam)
SIDE_TILT = _nam.SIDE_TILT

A = HERE.parents[1]
RGBA = A / "buoc2/work/rgba"
GLAIVE = str(RGBA / "guandao_v1.png")
PICK = str(RGBA / "pickaxe_v1.png")
CODE = "hero_chien_nu"
GLAIVE_H = 0.85        # đao nhỏ hơn bản nam (0.95)


def _tool(z, flip=False):
    return {"name": "tool", "bone": "tool", "z": z, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
            "visible": False, "flip": flip}


DOWN = {
    "src": str(RGBA / "chien_nu_down_rig_v1.png"),
    "feet_x": 524,
    "bones": {
        "root": (None, (524, 1144)),
        "body": ("root", (524, 965)),
        "head": ("body", (520, 565)),
        "arm_l": ("body", (360, 670)),
        "arm_r": ("body", (712, 672)),
        "weapon": ("arm_l", (306, 850)),
        "tool": ("arm_l", (306, 850)),
        "leg_l": ("root", (450, 965)),
        "leg_r": ("root", (610, 975)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(250, 30), (840, 30), (840, 620), (720, 615), (640, 572), (560, 577), (420, 577),
                  (330, 556), (250, 552)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(300, 700), (392, 712), (398, 760), (370, 800), (362, 905), (258, 905), (258, 740)],
         "fills": [{"poly": [(320, 640), (400, 650), (395, 715), (310, 705)], "sample": (310, 735)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(668, 712), (760, 700), (792, 740), (792, 948), (688, 948), (675, 860), (662, 780)],
         "fills": [{"poly": [(660, 650), (750, 650), (760, 705), (670, 715)], "sample": (750, 740)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(345, 1000), (522, 1000), (522, 1115), (345, 1115)],
         "fills": [{"poly": [(400, 960), (500, 960), (500, 1004), (400, 1004)], "sample": (440, 1015)}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(525, 1015), (695, 1015), (695, 1150), (525, 1150)],
         "fills": [{"poly": [(560, 975), (660, 975), (660, 1020), (560, 1020)], "sample": (610, 1028)}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(440, 530), (600, 530), (600, 590), (440, 590)], "sample": (520, 600)}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": GLAIVE, "height_frac": GLAIVE_H, "grip_frac": 0.68},
        _tool(8),
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

UP = {
    "src": str(RGBA / "chien_nu_up_rig_v2.png"),
    "feet_x": 458,
    "bones": {
        "root": (None, (458, 1127)),
        "body": ("root", (458, 960)),
        "head": ("body", (460, 545)),
        "arm_l": ("body", (230, 655)),
        "arm_r": ("body", (690, 655)),
        "weapon": ("arm_r", (730, 860)),
        "tool": ("arm_r", (730, 860)),
        "leg_l": ("root", (345, 960)),
        "leg_r": ("root", (570, 960)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,   # gồm cả đuôi tóc buông dọc lưng
         "poly": [(120, 30), (810, 30), (810, 545), (565, 545), (565, 680), (435, 680), (435, 545), (120, 545)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(140, 700), (255, 705), (268, 760), (250, 800), (240, 922), (132, 922)],
         "fills": [{"poly": [(190, 620), (270, 630), (265, 710), (170, 700)], "sample": (205, 722)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(785, 700), (670, 705), (658, 760), (676, 800), (686, 922), (792, 922)],
         "fills": [{"poly": [(650, 630), (735, 620), (755, 700), (660, 710)], "sample": (730, 722)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(268, 1000), (422, 1000), (422, 1135), (268, 1135)],
         "fills": [{"poly": [(300, 955), (395, 955), (395, 1004), (300, 1004)], "sample": (345, 1015)}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(495, 1000), (652, 1000), (652, 1135), (495, 1135)],
         "fills": [{"poly": [(520, 955), (615, 955), (615, 1004), (520, 1004)], "sample": (570, 1015)}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(435, 540), (565, 540), (565, 685), (435, 685)], "sample": (500, 705)}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": GLAIVE, "height_frac": GLAIVE_H, "grip_frac": 0.68,
         "flip": True},
        _tool(2, flip=True),
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

SIDE = {
    "src": str(RGBA / "chien_nu_side_rig_v1.png"),
    "feet_x": 511,
    "bones": {
        "root": (None, (511, 1140)),
        "body": ("root", (505, 960)),
        "head": ("body", (520, 565)),
        "arm_f": ("body", (405, 660)),
        "arm_n": ("body", (430, 660)),
        "weapon": ("arm_n", (440, 890)),
        "tool": ("arm_n", (440, 890)),
        "leg_b": ("root", (405, 960)),
        "leg_f": ("root", (600, 960)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,   # gồm đuôi ngựa buông sau lưng
         "poly": [(90, 30), (770, 30), (770, 560), (640, 577), (560, 577), (470, 562), (360, 562),
                  (340, 650), (90, 650)]},
        {"name": "pad", "bone": "body", "z": 7,
         "poly": [(345, 580), (500, 580), (522, 630), (502, 728), (350, 728)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(380, 728), (482, 728), (488, 850), (492, 948), (395, 948), (372, 850)],
         "fills": [{"poly": [(390, 640), (475, 640), (480, 730), (385, 730)], "sample": (420, 748)}]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(298, 1000), (472, 1000), (472, 1145), (298, 1145)],
         "fills": [{"poly": [(370, 955), (445, 955), (445, 1004), (370, 1004)], "sample": (405, 1015)}]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(528, 1000), (725, 1000), (725, 1130), (528, 1130)],
         "fills": [{"poly": [(560, 955), (635, 955), (635, 1004), (560, 1004)], "sample": (600, 1015)}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(375, 728), (492, 728), (492, 850), (375, 850)], "sample": (560, 793)},
                   {"poly": [(375, 850), (497, 850), (497, 948), (375, 948)], "sample": (600, 900)},
                   {"poly": [(440, 530), (600, 530), (600, 592), (440, 592)], "sample": (520, 620)}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 5, "image": GLAIVE, "height_frac": GLAIVE_H, "grip_frac": 0.72,
         "bake_rot": SIDE_TILT},
        _tool(9),
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": SIDE_TILT},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
RIDE_COLORS = {"pants": "#8C2A22", "boot": "#6B3A22"}   # cùng bản nam: quần đỏ sẫm, giày da nâu

ANIM_LIST = anim_list(_nam.attack, _nam.cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
