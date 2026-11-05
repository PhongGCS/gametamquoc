"""
Spec rig — hero_muu_nu (Quân Sư nữ). Cùng hệ với hero_muu_nam: cùng quạt, cùng attack/cast.
Ảnh xuống / lên trùng bố cục bản nam (bbox giống), chỉ khác vạt váy dài hơn -> kế thừa spec nam, thay ảnh + chân.
Toạ độ theo ảnh gốc: art/buoc2/work/rgba/muu_nu_<dir>_rig_v1.png (896×1200).
"""

import copy
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from anims_common import anim_list  # noqa: E402

_s = importlib.util.spec_from_file_location("hero_muu_nam", HERE / "hero_muu_nam.py")
_nam = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_nam)

RGBA = HERE.parents[1] / "buoc2/work/rgba"
CODE = "hero_muu_nu"


def _legs_dress(parts, lp, rp):
    """Váy dài: chỉ lộ giày dưới gấu váy -> cắt thấp hơn, vẽ bù cẳng chân dưới váy."""
    for p in parts:
        if p["name"] == lp:
            p["poly"] = [(296, 1062), (434, 1062), (434, 1118), (296, 1118)]
            p["fills"] = [{"poly": [(330, 1000), (405, 1000), (405, 1066), (330, 1066)], "sample": (360, 1082)}]
        if p["name"] == rp:
            p["poly"] = [(504, 1062), (642, 1062), (642, 1118), (504, 1118)]
            p["fills"] = [{"poly": [(530, 1000), (605, 1000), (605, 1066), (530, 1066)], "sample": (575, 1082)}]


DOWN = copy.deepcopy(_nam.DOWN)
DOWN["src"] = str(RGBA / "muu_nu_down_rig_v1.png")
DOWN["bones"]["leg_l"] = ("root", (368, 1000))
DOWN["bones"]["leg_r"] = ("root", (568, 1000))
_legs_dress(DOWN["parts"], "leg_l", "leg_r")

UP = copy.deepcopy(_nam.UP)
UP["src"] = str(RGBA / "muu_nu_up_rig_v1.png")
UP["bones"]["root"] = (None, (468, 1103))
UP["bones"]["leg_l"] = ("root", (368, 1000))
UP["bones"]["leg_r"] = ("root", (568, 1000))
_legs_dress(UP["parts"], "leg_l", "leg_r")

SIDE = {
    "src": str(RGBA / "muu_nu_side_rig_v1.png"),
    "feet_x": 488,
    "bones": {
        "root": (None, (488, 1119)),
        "body": ("root", (488, 1000)),
        "head": ("body", (480, 555)),
        "arm_f": ("body", (405, 640)),
        "arm_n": ("body", (430, 640)),
        "weapon": ("arm_n", (400, 880)),
        "tool": ("arm_n", (400, 880)),
        "leg_b": ("root", (360, 1000)),
        "leg_f": ("root", (610, 1000)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(150, 30), (790, 30), (790, 548), (560, 552), (520, 566), (430, 561), (380, 541), (150, 541)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,   # tay áo rộng đè trước thân
         "poly": [(380, 598), (470, 608), (480, 800), (472, 862), (452, 938), (342, 938), (308, 850), (316, 790),
                  (350, 700)]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(286, 1060), (432, 1060), (432, 1128), (286, 1128)],
         "fills": [{"poly": [(320, 1000), (400, 1000), (400, 1064), (320, 1064)], "sample": (360, 1078)}]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(543, 1058), (695, 1058), (695, 1124), (543, 1124)],
         "fills": [{"poly": [(570, 1000), (650, 1000), (650, 1062), (570, 1062)], "sample": (610, 1072)}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(305, 596), (482, 596), (482, 940), (305, 940)], "inpaint": True},
                   {"poly": [(420, 520), (560, 520), (560, 592), (420, 592)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": _nam.FAN, "height_frac": _nam.FAN_H,
         "grip_frac": _nam.FAN_GRIP},
        {"name": "tool", "bone": "tool", "z": 9, "image": _nam.PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "die_lift": 30},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}
RIDE_COLORS = _nam.RIDE_COLORS

ANIM_LIST = anim_list(_nam.attack, _nam.cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
