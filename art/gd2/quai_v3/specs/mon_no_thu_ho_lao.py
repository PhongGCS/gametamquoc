"""
Spec rig — mon_no_thu_ho_lao (Nỏ Thủ Hổ Lao, H tầm xa, vùng 3 cấp 39). Ảnh gốc work/rgba/no_thu_ho_lao_<dir>_rig.png
(nano down, pro up/side). Nỏ dùng lại art/gear/A/work/rgba/weapon_no_p3.png (0 credit). Đòn: bắn nỏ (h_common.shoot),
frame 4 = bắn (client sinh đạn fx_mon_no_tien ở frame này).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, shoot  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_no_thu_ho_lao"
H = 94
WPN = str(RGBA / "w_no.png")
W_H, W_GRIP = 0.62, 0.62
DT, ST = -8, -30

DOWN = {
    "src": str(RGBA / "no_thu_ho_lao_down_rig.png"),
    "feet_x": 435, "height_px": H,
    "bones": {
        "root": (None, (435, 1112)),
        "body": ("root", (440, 900)),
        "head": ("body", (440, 555)),
        "arm_l": ("body", (290, 645)),
        "arm_r": ("body", (590, 645)),
        "weapon": ("arm_l", (228, 815)),
        "leg_l": ("root", (355, 920)),
        "leg_r": ("root", (528, 925)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(150, 40), (760, 40), (760, 552), (560, 552), (310, 548), (150, 548)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(170, 655), (250, 640), (300, 650), (296, 700), (277, 752), (264, 800), (252, 870), (170, 870)],
         "fills": [{"poly": [(285, 620), (330, 620), (330, 720), (295, 720)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(582, 650), (640, 645), (710, 700), (710, 885), (602, 885), (600, 820), (596, 760), (586, 700)],
         "fills": [{"poly": [(550, 620), (590, 620), (590, 720), (575, 720)], "inpaint": True}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(262, 930), (428, 930), (428, 1080), (262, 1080)],
         "fills": [{"poly": [(290, 880), (420, 880), (420, 940), (290, 940)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(448, 930), (605, 930), (605, 1125), (448, 1125)],
         "fills": [{"poly": [(455, 880), (595, 880), (595, 940), (455, 940)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(320, 520), (560, 520), (560, 600), (320, 600)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": DT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "dtilt": DT},
}

UP = {
    "src": str(RGBA / "no_thu_ho_lao_up_rig.png"),
    "feet_x": 450, "height_px": H,
    "bones": {
        "root": (None, (450, 1115)),
        "body": ("root", (450, 905)),
        "head": ("body", (450, 580)),
        "arm_l": ("body", (285, 655)),
        "arm_r": ("body", (612, 655)),
        "weapon": ("arm_r", (668, 860)),
        "leg_l": ("root", (365, 945)),
        "leg_r": ("root", (540, 945)),
    },
    "parts": [
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(195, 645), (265, 622), (305, 642), (300, 700), (285, 760), (272, 800), (262, 865), (195, 865)],
         "fills": [{"poly": [(280, 620), (330, 620), (330, 720), (295, 720)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(600, 642), (650, 630), (715, 680), (715, 900), (640, 900), (625, 830), (612, 760), (600, 700)],
         "fills": [{"poly": [(570, 620), (610, 620), (610, 720), (590, 720)], "inpaint": True}]},
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(150, 40), (780, 40), (780, 578), (150, 578)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(280, 950), (452, 950), (452, 1100), (280, 1100)],
         "fills": [{"poly": [(300, 900), (445, 900), (445, 958), (300, 958)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(462, 950), (625, 950), (625, 1125), (462, 1125)],
         "fills": [{"poly": [(465, 900), (600, 900), (600, 958), (465, 958)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(300, 560), (600, 560), (600, 610), (300, 610)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "flip": True, "bake_rot": DT},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "dtilt": DT},
}

SIDE = {
    "src": str(RGBA / "no_thu_ho_lao_side_rig.png"),
    "feet_x": 450, "height_px": H,
    "bones": {
        "root": (None, (450, 1130)),
        "body": ("root", (440, 965)),
        "head": ("body", (450, 575)),
        "arm_f": ("body", (375, 645)),
        "arm_n": ("body", (385, 645)),
        "weapon": ("arm_n", (402, 885)),
        "leg_b": ("root", (355, 975)),
        "leg_f": ("root", (480, 970)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(120, 20), (780, 20), (780, 582), (650, 582), (470, 576), (340, 562), (120, 562)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(322, 622), (425, 615), (442, 680), (442, 770), (448, 830), (452, 938), (358, 938), (352, 860),
                  (342, 800), (328, 740), (318, 680)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(270, 990), (412, 990), (412, 1140), (270, 1140)],
         "fills": [{"poly": [(290, 945), (410, 945), (410, 995), (290, 995)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(412, 985), (670, 985), (670, 1125), (412, 1125)],
         "fills": [{"poly": [(415, 945), (560, 945), (560, 990), (415, 990)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(320, 620), (452, 620), (452, 940), (320, 940)], "inpaint": True},
                   {"poly": [(330, 545), (560, 545), (560, 615), (330, 615)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": ST},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": ST, "die_lift": 30},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(shoot)
ANIMS = {d: ANIM_LIST for d in DIRS}
