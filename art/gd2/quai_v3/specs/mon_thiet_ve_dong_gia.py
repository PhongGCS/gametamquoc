"""
Spec rig — mon_thiet_ve_dong_gia (Thiết Vệ Đổng Gia, H cận chiến nặng, vùng 3 cấp 50). Ảnh gốc
work/rgba/thiet_ve_dong_gia_<dir>_rig.png (nano down, pro up/side). Vũ khí: rìu lớn dùng lại buoc2 axe_v1 (0 credit),
phóng to hơn Sơn Tặc. Đòn: bổ rìu (h_common.chop). Giáp vai (pauldron) đi theo tay.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, chop  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_thiet_ve_dong_gia"
H = 94
WPN = str(RGBA / "w_axe.png")
W_H, W_GRIP = 0.48, 0.80
ST = -30

DOWN = {
    "src": str(RGBA / "thiet_ve_dong_gia_down_rig.png"),
    "feet_x": 430, "height_px": H,
    "bones": {
        "root": (None, (430, 1118)),
        "body": ("root", (430, 950)),
        "head": ("body", (430, 570)),
        "arm_l": ("body", (253, 610)),
        "arm_r": ("body", (605, 610)),
        "weapon": ("arm_l", (205, 825)),
        "leg_l": ("root", (320, 965)),
        "leg_r": ("root", (535, 970)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(120, 30), (720, 30), (720, 495), (600, 495), (525, 522), (500, 560), (460, 580), (300, 580),
                  (255, 545), (230, 505), (120, 505)]},
        {"name": "arm_l", "bone": "arm_l", "z": 6,
         "poly": [(150, 515), (262, 515), (292, 560), (282, 640), (268, 700), (264, 800), (262, 875), (150, 875)],
         "fills": [{"poly": [(255, 560), (310, 560), (310, 720), (268, 720)], "sample": (300, 640)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 6,
         "poly": [(540, 518), (712, 518), (730, 600), (730, 912), (602, 912), (600, 800), (598, 700), (560, 660),
                  (540, 600)],
         "fills": [{"poly": [(540, 560), (600, 560), (600, 720), (560, 720)], "sample": (530, 700)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(235, 978), (405, 978), (405, 1085), (235, 1085)],
         "fills": [{"poly": [(260, 930), (400, 930), (400, 985), (260, 985)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(470, 982), (605, 982), (605, 1125), (470, 1125)],
         "fills": [{"poly": [(475, 930), (600, 930), (600, 990), (475, 990)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(290, 520), (560, 520), (560, 610), (290, 610)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": -25},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "dtilt": -25},
}

UP = {
    "src": str(RGBA / "thiet_ve_dong_gia_up_rig.png"),
    "feet_x": 450, "height_px": H,
    "bones": {
        "root": (None, (450, 1130)),
        "body": ("root", (450, 960)),
        "head": ("body", (450, 515)),
        "arm_l": ("body", (265, 615)),
        "arm_r": ("body", (625, 615)),
        "weapon": ("arm_r", (682, 851)),
        "leg_l": ("root", (340, 970)),
        "leg_r": ("root", (560, 975)),
    },
    "parts": [
        {"name": "arm_l", "bone": "arm_l", "z": 6,
         "poly": [(150, 518), (292, 518), (312, 570), (287, 640), (277, 720), (274, 875), (150, 875)],
         "fills": [{"poly": [(270, 560), (320, 560), (320, 720), (280, 720)], "sample": (350, 700)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 6,
         "poly": [(560, 518), (705, 518), (735, 600), (740, 915), (620, 915), (605, 800), (600, 700), (570, 650)],
         "fills": [{"poly": [(560, 560), (612, 560), (612, 720), (575, 720)], "sample": (540, 700)}]},
        {"name": "head", "bone": "head", "z": 7, "poly": [(150, 30), (780, 30), (780, 516), (150, 516)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(270, 985), (440, 985), (440, 1115), (270, 1115)],
         "fills": [{"poly": [(290, 940), (430, 940), (430, 990), (290, 990)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(465, 988), (650, 988), (650, 1140), (465, 1140)],
         "fills": [{"poly": [(470, 940), (630, 940), (630, 995), (470, 995)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(300, 500), (600, 500), (600, 560), (300, 560)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

SIDE = {
    "src": str(RGBA / "thiet_ve_dong_gia_side_rig.png"),
    "feet_x": 430, "height_px": H,
    "bones": {
        "root": (None, (430, 1145)),
        "body": ("root", (430, 970)),
        "head": ("body", (470, 560)),
        "arm_f": ("body", (375, 590)),
        "arm_n": ("body", (385, 590)),
        "weapon": ("arm_n", (382, 885)),
        "leg_b": ("root", (400, 980)),
        "leg_f": ("root", (485, 978)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(120, 30), (820, 30), (820, 640), (640, 640), (560, 562), (500, 540), (400, 520), (320, 515),
                  (290, 562), (120, 562)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(272, 515), (472, 515), (502, 600), (472, 680), (452, 760), (458, 840), (472, 938), (360, 938),
                  (300, 852), (290, 760), (280, 680)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(320, 988), (440, 988), (440, 1075), (482, 1075), (482, 1152), (320, 1152)],
         "fills": [{"poly": [(340, 940), (440, 940), (440, 995), (340, 995)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(440, 982), (565, 982), (565, 1088), (440, 1088)],
         "fills": [{"poly": [(440, 940), (545, 940), (545, 990), (440, 990)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(290, 560), (480, 560), (480, 940), (290, 940)], "sample": (520, 700)},
                   {"poly": [(330, 500), (600, 500), (600, 600), (330, 600)], "inpaint": True}]},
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
