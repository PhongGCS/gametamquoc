"""
Spec rig — mon_hoan_quan (Hoạn Quan Áo Tím, H phép vùng độc, vùng 3 cấp 47). Ảnh gốc work/rgba/hoan_quan_<dir>_rig.png
(nano down, pro up/side). Phất trần: source/raw/whisk.png (nano). Đòn: vung phất trần (h_common.chop) — frame 4 = ném,
client sinh đạn fx_mon_binh_doc (bình độc) + vùng độc. Áo dài che chân: chân chỉ là ống quần trắng + giày.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_hoan_quan"
H = 94
WPN = str(RGBA / "whisk.png")
W_H, W_GRIP = 0.29, 0.16
ST = -15

DOWN = {
    "src": str(RGBA / "hoan_quan_down_rig.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1117)),
        "body": ("root", (440, 990)),
        "head": ("body", (440, 540)),
        "arm_l": ("body", (319, 600)),
        "arm_r": ("body", (590, 600)),
        "weapon": ("arm_l", (250, 840)),
        "leg_l": ("root", (340, 995)),
        "leg_r": ("root", (550, 1000)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(110, 40), (810, 40), (810, 520), (500, 520), (470, 545), (330, 545), (300, 520), (110, 520)]},
        {"name": "arm_l", "bone": "arm_l", "z": 6,
         "poly": [(195, 600), (300, 562), (332, 600), (322, 700), (302, 790), (292, 875), (195, 875)],
         "fills": [{"poly": [(300, 600), (345, 600), (345, 800), (300, 800)], "sample": (320, 700)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 6,
         "poly": [(558, 562), (640, 580), (705, 700), (705, 915), (590, 915), (580, 800), (558, 700)],
         "fills": [{"poly": [(540, 600), (585, 600), (585, 800), (555, 800)], "sample": (560, 700)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(265, 1005), (412, 1005), (412, 1082), (265, 1082)]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(492, 1005), (610, 1005), (610, 1127), (492, 1127)]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(330, 515), (560, 515), (560, 580), (330, 580)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

UP = {
    "src": str(RGBA / "hoan_quan_up_rig.png"),
    "feet_x": 450, "height_px": H,
    "bones": {
        "root": (None, (450, 1117)),
        "body": ("root", (450, 990)),
        "head": ("body", (450, 538)),
        "arm_l": ("body", (330, 600)),
        "arm_r": ("body", (560, 600)),
        "weapon": ("arm_r", (650, 860)),
        "leg_l": ("root", (340, 1000)),
        "leg_r": ("root", (550, 1010)),
    },
    "parts": [
        {"name": "arm_l", "bone": "arm_l", "z": 6,
         "poly": [(185, 580), (300, 555), (348, 600), (332, 700), (302, 800), (296, 915), (185, 915)],
         "fills": [{"poly": [(310, 600), (360, 600), (360, 800), (310, 800)], "sample": (360, 700)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 6,
         "poly": [(538, 560), (640, 580), (705, 690), (705, 925), (598, 925), (588, 800), (558, 700)],
         "fills": [{"poly": [(530, 600), (575, 600), (575, 800), (540, 800)], "sample": (540, 700)}]},
        {"name": "head", "bone": "head", "z": 7, "poly": [(60, 30), (820, 30), (820, 535), (60, 535)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(275, 1012), (402, 1012), (402, 1112), (275, 1112)]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(468, 1015), (628, 1015), (628, 1127), (468, 1127)]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(320, 510), (590, 510), (590, 570), (320, 570)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

SIDE = {
    "src": str(RGBA / "hoan_quan_side_rig.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1145)),
        "body": ("root", (440, 1000)),
        "head": ("body", (470, 560)),
        "arm_f": ("body", (368, 610)),
        "arm_n": ("body", (375, 610)),
        "weapon": ("arm_n", (405, 890)),
        "leg_b": ("root", (410, 1030)),
        "leg_f": ("root", (488, 1025)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(50, 30), (830, 30), (830, 572), (560, 572), (520, 545), (380, 538), (50, 538)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(300, 610), (420, 605), (432, 700), (430, 840), (462, 860), (468, 938), (350, 938), (298, 880),
                  (292, 760)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(335, 1040), (445, 1040), (445, 1080), (482, 1080), (482, 1152), (335, 1152)]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(445, 1028), (565, 1028), (565, 1088), (445, 1088)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(300, 600), (470, 600), (470, 940), (300, 940)], "sample": (380, 700)},
                   {"poly": [(360, 520), (600, 520), (600, 600), (360, 600)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": ST},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": ST, "die_lift": 30, "wz": 7},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(chop)
ANIMS = {d: ANIM_LIST for d in DIRS}
