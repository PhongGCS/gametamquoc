"""
Spec rig — mon_tay_luong_binh (Tây Lương Binh, H, vùng 3 cấp 33). Ảnh gốc: work/rgba/tay_luong_binh_<dir>_rig.png
(nano phác down, pro up/side). Vũ khí: đao cán dài dùng lại art/gear/A/work/rgba/weapon_dao_p2.png (0 credit).
Đòn: đâm/chém đao kiểu giáo (h_common.thrust). Cao 94 px như quái người GĐ1.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from h_common import anim_list, thrust  # noqa: E402

RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_tay_luong_binh"
H = 94
WPN = str(RGBA / "w_dao.png")
W_H, W_GRIP = 0.84, 0.75
DT, ST = -12, -35

DOWN = {
    "src": str(RGBA / "tay_luong_binh_down_rig.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1115)),
        "body": ("root", (440, 885)),
        "head": ("body", (440, 540)),
        "arm_l": ("body", (300, 650)),
        "arm_r": ("body", (585, 650)),
        "weapon": ("arm_l", (236, 835)),
        "leg_l": ("root", (350, 900)),
        "leg_r": ("root", (525, 905)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(150, 40), (760, 40), (760, 505), (560, 505), (520, 532), (470, 554), (400, 560), (340, 548),
                  (300, 522), (150, 522)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(180, 668), (255, 660), (298, 668), (300, 705), (288, 760), (274, 820), (270, 890), (180, 890)],
         "fills": [{"poly": [(285, 640), (330, 640), (330, 730), (295, 730)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(578, 668), (630, 660), (700, 690), (700, 910), (600, 910), (600, 840), (594, 780), (584, 722)],
         "fills": [{"poly": [(555, 640), (595, 640), (595, 730), (575, 730)], "inpaint": True}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(262, 905), (425, 905), (425, 1090), (262, 1090)],
         "fills": [{"poly": [(285, 860), (420, 860), (420, 915), (285, 915)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(440, 910), (620, 910), (620, 1125), (440, 1125)],
         "fills": [{"poly": [(450, 860), (600, 860), (600, 920), (450, 920)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(320, 500), (560, 500), (560, 590), (320, 590)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": DT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "dtilt": DT},
}

UP = {
    "src": str(RGBA / "tay_luong_binh_up_rig.png"),
    "feet_x": 450, "height_px": H,
    "bones": {
        "root": (None, (450, 1105)),
        "body": ("root", (450, 900)),
        "head": ("body", (450, 525)),
        "arm_l": ("body", (298, 665)),
        "arm_r": ("body", (602, 665)),
        "weapon": ("arm_r", (655, 850)),
        "leg_l": ("root", (365, 915)),
        "leg_r": ("root", (535, 915)),
    },
    "parts": [
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(190, 672), (265, 664), (300, 674), (305, 712), (300, 762), (298, 830), (290, 905), (190, 905)],
         "fills": [{"poly": [(285, 640), (330, 640), (330, 730), (300, 730)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(598, 674), (640, 665), (720, 690), (720, 915), (615, 915), (612, 850), (605, 790), (598, 730)],
         "fills": [{"poly": [(570, 640), (605, 640), (605, 730), (585, 730)], "inpaint": True}]},
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(150, 40), (760, 40), (760, 520), (560, 520), (520, 540), (470, 548), (420, 548), (380, 535),
                  (330, 520), (150, 520)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(265, 918), (447, 918), (447, 1100), (265, 1100)],
         "fills": [{"poly": [(290, 870), (440, 870), (440, 925), (290, 925)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(455, 918), (645, 918), (645, 1115), (455, 1115)],
         "fills": [{"poly": [(460, 870), (610, 870), (610, 925), (460, 925)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(330, 500), (565, 500), (565, 585), (330, 585)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "flip": True, "bake_rot": DT},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "dtilt": DT},
}

SIDE = {
    "src": str(RGBA / "tay_luong_binh_side_rig_v3.png"),
    "feet_x": 430, "height_px": H,
    "bones": {
        "root": (None, (430, 1128)),
        "body": ("root", (420, 960)),
        "head": ("body", (440, 548)),
        "arm_f": ("body", (335, 650)),
        "arm_n": ("body", (345, 650)),
        "weapon": ("arm_n", (390, 878)),
        "leg_b": ("root", (370, 925)),
        "leg_f": ("root", (465, 920)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(120, 20), (760, 20), (760, 592), (520, 592), (480, 562), (420, 545), (330, 522), (120, 522)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(290, 632), (370, 626), (390, 690), (402, 740), (412, 808), (438, 848), (438, 928), (345, 928),
                  (338, 835), (310, 800), (298, 722)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(312, 918), (415, 918), (415, 1060), (465, 1060), (465, 1142), (312, 1142)],
         "fills": [{"poly": [(330, 880), (415, 880), (415, 925), (330, 925)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(415, 905), (535, 905), (535, 1072), (415, 1072)],
         "fills": [{"poly": [(415, 880), (515, 880), (515, 910), (415, 910)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(300, 620), (440, 620), (440, 930), (300, 930)], "inpaint": True},
                   {"poly": [(330, 515), (560, 515), (560, 600), (330, 600)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": WPN, "height_frac": W_H, "grip_frac": W_GRIP,
         "bake_rot": ST},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": ST, "die_lift": 30},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
ANIM_LIST = anim_list(thrust)
ANIMS = {d: ANIM_LIST for d in DIRS}
