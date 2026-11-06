"""
Spec rig — mon_thich_khach (Thích Khách, H ẩn thân / đánh lén, vùng 3 cấp 45). Ảnh gốc work/rgba/thich_khach_<dir>_rig.png
(nano down, pro up/side). Dao găm: source/raw/dagger.png (nano). Đòn: đâm dao găm nhanh (h_common.thrust).
Ẩn thân do client (alpha), không vẽ riêng.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_thich_khach"
H = 94
WPN = str(RGBA / "dagger.png")
W_H, W_GRIP = 0.32, 0.74
DT, ST = -10, -20

DOWN = {
    "src": str(RGBA / "thich_khach_down_rig.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1112)),
        "body": ("root", (440, 900)),
        "head": ("body", (440, 552)),
        "arm_l": ("body", (275, 630)),
        "arm_r": ("body", (600, 640)),
        "weapon": ("arm_l", (245, 835)),
        "leg_l": ("root", (345, 905)),
        "leg_r": ("root", (515, 905)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(120, 40), (665, 40), (665, 500), (560, 522), (520, 550), (300, 550), (120, 550)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(170, 610), (255, 590), (302, 620), (296, 690), (290, 750), (292, 810), (292, 875), (170, 875)],
         "fills": [{"poly": [(270, 600), (320, 600), (320, 720), (290, 720)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(585, 620), (640, 605), (710, 660), (710, 915), (598, 915), (590, 800), (585, 700)],
         "fills": [{"poly": [(560, 600), (600, 600), (600, 720), (585, 720)], "inpaint": True}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(265, 912), (425, 912), (425, 1080), (265, 1080)],
         "fills": [{"poly": [(285, 860), (420, 860), (420, 920), (285, 920)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(440, 912), (600, 912), (600, 1122), (440, 1122)],
         "fills": [{"poly": [(450, 860), (590, 860), (590, 920), (450, 920)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(320, 520), (560, 520), (560, 600), (320, 600)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": DT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "dtilt": DT, "slide": 0},
}

UP = {
    "src": str(RGBA / "thich_khach_up_rig.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1112)),
        "body": ("root", (440, 900)),
        "head": ("body", (443, 550)),
        "arm_l": ("body", (262, 640)),
        "arm_r": ("body", (620, 640)),
        "weapon": ("arm_r", (650, 850)),
        "leg_l": ("root", (330, 905)),
        "leg_r": ("root", (555, 905)),
    },
    "parts": [
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(175, 620), (250, 600), (302, 630), (294, 700), (287, 780), (287, 912), (175, 912)],
         "fills": [{"poly": [(265, 600), (315, 600), (315, 720), (290, 720)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(595, 620), (650, 600), (725, 650), (725, 912), (615, 912), (605, 800), (598, 700)],
         "fills": [{"poly": [(570, 600), (612, 600), (612, 720), (595, 720)], "inpaint": True}]},
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(200, 40), (760, 40), (760, 548), (290, 548), (200, 515)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(250, 912), (440, 912), (440, 1120), (250, 1120)],
         "fills": [{"poly": [(270, 860), (430, 860), (430, 920), (270, 920)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(450, 912), (630, 912), (630, 1120), (450, 1120)],
         "fills": [{"poly": [(455, 860), (610, 860), (610, 920), (455, 920)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(300, 520), (590, 520), (590, 600), (300, 600)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "flip": True, "bake_rot": DT},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "dtilt": DT, "slide": 0},
}

SIDE = {
    "src": str(RGBA / "thich_khach_side_rig.png"),
    "feet_x": 430, "height_px": H,
    "bones": {
        "root": (None, (430, 1145)),
        "body": ("root", (430, 960)),
        "head": ("body", (450, 560)),
        "arm_f": ("body", (370, 650)),
        "arm_n": ("body", (378, 650)),
        "weapon": ("arm_n", (390, 880)),
        "leg_b": ("root", (390, 925)),
        "leg_f": ("root", (482, 920)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(180, 40), (780, 40), (780, 556), (180, 556)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(330, 622), (420, 618), (432, 700), (432, 800), (438, 930), (340, 930), (335, 820), (325, 700)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(322, 915), (440, 915), (440, 1060), (482, 1060), (482, 1152), (322, 1152)],
         "fills": [{"poly": [(340, 870), (440, 870), (440, 925), (340, 925)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(440, 905), (565, 905), (565, 1082), (440, 1082)],
         "fills": [{"poly": [(440, 870), (545, 870), (545, 910), (440, 910)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(320, 620), (445, 620), (445, 930), (320, 930)], "sample": (470, 700)},
                   {"poly": [(330, 540), (580, 540), (580, 610), (330, 610)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": ST},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": ST, "die_lift": 30, "slide": 0},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
