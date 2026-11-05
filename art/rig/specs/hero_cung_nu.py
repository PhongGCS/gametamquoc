"""
Spec rig — hero_cung_nu (Thần Xạ nữ). Cùng hệ với hero_cung_nam: cùng cung, cùng attack/cast.
Hướng xuống trùng bố cục bản nam (bbox giống) -> kế thừa; hướng lên / ngang khai báo riêng.
Hướng ngang ảnh gốc ĐÃ quay sang phải -> không lật (khác bản nam).
Toạ độ theo ảnh gốc: art/buoc2/work/rgba/cung_nu_<dir>_rig_v1.png (896×1200).
"""

import copy
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from anims_common import anim_list  # noqa: E402

_s = importlib.util.spec_from_file_location("hero_cung_nam", HERE / "hero_cung_nam.py")
_nam = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_nam)

RGBA = HERE.parents[1] / "buoc2/work/rgba"
CODE = "hero_cung_nu"
BOW, PICK, BOW_H, BOW_GRIP = _nam.BOW, _nam.PICK, _nam.BOW_H, _nam.BOW_GRIP

DOWN = copy.deepcopy(_nam.DOWN)
DOWN["src"] = str(RGBA / "cung_nu_down_rig_v1.png")

UP = {
    "src": str(RGBA / "cung_nu_up_rig_v1.png"),
    "feet_x": 456,
    "bones": {
        "root": (None, (456, 1094)),
        "body": ("root", (456, 900)),
        "head": ("body", (450, 560)),
        "arm_l": ("body", (265, 660)),
        "arm_r": ("body", (640, 660)),
        "weapon": ("arm_l", (232, 860)),
        "tool": ("arm_l", (232, 860)),
        "leg_l": ("root", (370, 900)),
        "leg_r": ("root", (530, 900)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7, "poly": [(170, 40), (770, 40), (770, 560), (170, 560)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(195, 700), (300, 710), (310, 760), (296, 800), (290, 918), (185, 918)],
         "fills": [{"poly": [(230, 620), (310, 630), (305, 710), (215, 700)], "sample": (245, 722)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(710, 700), (608, 712), (598, 760), (612, 800), (620, 922), (722, 922)],
         "fills": [{"poly": [(590, 630), (680, 620), (690, 700), (600, 712)], "sample": (670, 722)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(295, 935), (450, 935), (450, 1108), (295, 1108)],
         "fills": [{"poly": [(335, 895), (425, 895), (425, 940), (335, 940)], "sample": (370, 955)}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(452, 935), (620, 935), (620, 1108), (452, 1108)],
         "fills": [{"poly": [(480, 895), (575, 895), (575, 940), (480, 940)], "sample": (540, 955)}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": BOW, "height_frac": BOW_H, "grip_frac": BOW_GRIP,
         "flip": True},
        {"name": "tool", "bone": "tool", "z": 8, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "up", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

SIDE = {
    "src": str(RGBA / "cung_nu_side_rig_v1.png"),
    "feet_x": 491,
    "bones": {
        "root": (None, (491, 1117)),
        "body": ("root", (491, 905)),
        "head": ("body", (520, 560)),
        "arm_f": ("body", (350, 660)),     # tay phía sau (bên trái ảnh), vẫn thấy cạnh thân
        "arm_n": ("body", (640, 660)),     # tay phía trước (bên phải ảnh), cầm cung
        "weapon": ("arm_n", (654, 874)),
        "tool": ("arm_n", (654, 874)),
        "leg_b": ("root", (410, 905)),
        "leg_f": ("root", (565, 905)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(250, 50), (810, 50), (810, 555), (640, 560), (560, 570), (470, 565), (380, 560), (360, 650),
                  (250, 650)]},
        {"name": "arm_n", "bone": "arm_n", "z": 4,
         "poly": [(600, 700), (690, 700), (722, 760), (722, 918), (612, 918), (605, 850), (590, 780)],
         "fills": [{"poly": [(590, 630), (680, 630), (690, 705), (600, 705)], "sample": (660, 722)}]},
        {"name": "arm_f", "bone": "arm_f", "z": 2,
         "poly": [(290, 700), (385, 705), (398, 760), (385, 800), (372, 938), (276, 938), (276, 740)],
         "fills": [{"poly": [(320, 630), (395, 640), (398, 705), (310, 700)], "sample": (330, 722)}]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(296, 940), (460, 940), (460, 1128), (296, 1128)],
         "fills": [{"poly": [(370, 900), (450, 900), (450, 945), (370, 945)], "sample": (410, 960)}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(462, 940), (695, 940), (695, 1128), (462, 1128)],
         "fills": [{"poly": [(520, 900), (610, 900), (610, 945), (520, 945)], "sample": (565, 960)}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(430, 520), (600, 520), (600, 590), (430, 590)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 5, "image": BOW, "height_frac": BOW_H, "grip_frac": BOW_GRIP},
        {"name": "tool", "bone": "tool", "z": 9, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "die_lift": 32, "gather_dip": 45, "gather_lift3": -40},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
RIDE_COLORS = _nam.RIDE_COLORS

ANIM_LIST = anim_list(_nam.attack, _nam.cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
