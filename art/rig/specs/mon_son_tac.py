"""
Spec rig — mon_son_tac (Sơn Tặc, quái người cấp 5). Ảnh gốc đã tách nền:
art/mon_human/work/rgba/son_tac_<dir>_rig_v*.png (864×1184). Rìu ngắn: art/mon_human/work/rgba/axe_v1.png.
Cao 96 px như hero (STYLE_GUIDE §3: 92–96). Hàng (MON_ROWS): idle 4 · walk 6 · attack 6 (bổ rìu, 12 fps,
frame 4 trúng đòn) · hurt 2 · die 6. idle / walk / hurt / die dùng chung art/rig/anims_common.py.

Quy ước góc (Godot, trục y hướng xuống): dương = quay chiều kim đồng hồ.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anims_common import _slide, die, hurt, idle, walk  # noqa: E402

A = Path(__file__).resolve().parents[2]          # art/
RGBA = A / "mon_human/work/rgba"
AXE = str(RGBA / "axe_v1.png")
H = 94   # cao 94 px lúc nghỉ -> nhấp nhô idle vẫn trong 92–96 (STYLE_GUIDE §3)
CODE = "mon_son_tac"
AXE_H, AXE_GRIP = 0.40, 0.83
SIDE_TILT = -30   # ngang: rìu ngả ra sau vai, lưỡi không đè lên mặt

DOWN = {
    "src": str(RGBA / "son_tac_down_rig_v1.png"),
    "feet_x": 445, "height_px": H,
    "bones": {
        "root": (None, (445, 1113)),
        "body": ("root", (445, 960)),
        "head": ("body", (445, 590)),
        "arm_l": ("body", (290, 650)),
        "arm_r": ("body", (600, 650)),
        "weapon": ("arm_l", (240, 868)),
        "leg_l": ("root", (355, 960)),
        "leg_r": ("root", (520, 965)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(120, 30), (780, 30), (780, 560), (570, 560), (540, 572), (505, 588), (455, 600), (400, 600),
                  (345, 591), (300, 575), (120, 575)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(195, 705), (252, 698), (300, 712), (302, 790), (286, 830), (282, 915), (195, 915)],
         "fills": [{"poly": [(250, 640), (312, 640), (305, 712), (248, 702)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(568, 705), (640, 690), (670, 720), (670, 930), (585, 930), (580, 830), (568, 765)],
         "fills": [{"poly": [(560, 640), (625, 640), (632, 705), (566, 705)], "inpaint": True}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(280, 978), (425, 978), (425, 1105), (280, 1105)],
         "fills": [{"poly": [(300, 925), (412, 925), (412, 982), (300, 982)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(440, 985), (605, 985), (605, 1125), (440, 1125)],
         "fills": [{"poly": [(455, 925), (590, 925), (590, 990), (455, 990)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(335, 555), (565, 555), (565, 615), (335, 615)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": AXE, "height_frac": AXE_H, "grip_frac": AXE_GRIP,
         "flip": True, "bake_rot": 15},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

UP = {
    "src": str(RGBA / "son_tac_up_rig_v2.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1111)),
        "body": ("root", (440, 960)),
        "head": ("body", (440, 590)),
        "arm_l": ("body", (295, 655)),
        "arm_r": ("body", (592, 655)),
        "weapon": ("arm_r", (640, 878)),
        "leg_l": ("root", (350, 960)),
        "leg_r": ("root", (515, 960)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(120, 30), (780, 30), (780, 560), (610, 560), (580, 585), (520, 600), (320, 600), (120, 592)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(225, 710), (285, 702), (318, 738), (312, 800), (302, 905), (225, 905)],
         "fills": [{"poly": [(262, 650), (325, 650), (320, 712), (258, 708)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(575, 705), (640, 698), (685, 728), (685, 940), (600, 940), (590, 840), (572, 770)],
         "fills": [{"poly": [(560, 650), (622, 650), (632, 705), (570, 708)], "inpaint": True}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(280, 985), (425, 985), (425, 1090), (280, 1090)],
         "fills": [{"poly": [(300, 930), (410, 930), (410, 990), (300, 990)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(440, 990), (605, 990), (605, 1120), (440, 1120)],
         "fills": [{"poly": [(455, 930), (590, 930), (590, 995), (455, 995)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(320, 560), (590, 560), (590, 615), (320, 615)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": AXE, "height_frac": AXE_H, "grip_frac": AXE_GRIP,
         "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

SIDE = {
    "src": str(RGBA / "son_tac_side_rig_v2.png"),
    "feet_x": 455, "height_px": H,
    "bones": {
        "root": (None, (455, 1119)),
        "body": ("root", (450, 960)),
        "head": ("body", (450, 585)),
        "arm_f": ("body", (350, 625)),     # tay xa (sau thân)
        "arm_n": ("body", (360, 625)),     # tay gần (trước thân), cầm rìu
        "weapon": ("arm_n", (378, 900)),
        "leg_b": ("root", (405, 965)),     # chân gần (thấp hơn, vẽ trước)
        "leg_f": ("root", (480, 960)),     # chân xa
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(120, 30), (720, 30), (720, 600), (560, 600), (500, 588), (440, 580), (380, 570), (340, 560),
                  (120, 560)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(298, 690), (390, 690), (392, 780), (408, 830), (418, 880), (418, 935), (345, 935), (340, 860),
                  (330, 800), (322, 750), (305, 725)],
         "fills": [{"poly": [(312, 615), (395, 615), (395, 692), (305, 692)], "inpaint": True}]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(340, 1000), (448, 1000), (448, 1062), (482, 1062), (482, 1130), (340, 1130)],
         "fills": [{"poly": [(355, 945), (448, 945), (448, 1004), (355, 1004)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(448, 975), (570, 975), (570, 1062), (448, 1062)],
         "fills": [{"poly": [(448, 940), (530, 940), (530, 980), (448, 980)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(296, 688), (422, 688), (422, 940), (296, 940)], "inpaint": True},
                   {"poly": [(340, 545), (560, 545), (560, 612), (340, 612)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 5, "image": AXE, "height_frac": AXE_H, "grip_frac": AXE_GRIP,
         "bake_rot": SIDE_TILT},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": SIDE_TILT, "die_lift": 30},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


def _n(a):
    """Đưa góc về (-180, 180]."""
    return (a + 180) % 360 - 180


def attack(f, n, role):
    # Bổ rìu: 0 thủ thế · 1-2 giơ rìu lên cao trên đầu (anticipation) · 3 bổ xuống · 4 TRÚNG (duỗi mạnh nhất) · 5 thu
    if role["dir"] == "side":
        arm = [0, 110, 165, 50, -60, -25][f]          # dương = ra sau / lên trên đầu
        world = [SIDE_TILT, -20, -60, 60, 135, 80][f]        # góc thế giới của rìu (0 = lưỡi hướng lên, 90 = chĩa tới)
        b = {"body": {"r": [0, -5, -8, 4, 9, 3][f], "x": [0, -1, -2, 1, 2, 0.5][f],
                      "sy": [1, 1.01, 1.02, 0.99, 0.96, 1][f]},
             "head": {"r": [0, -3, -5, 2, 5, 1][f]},
             "arm_n": {"r": arm}, "weapon": {"r": _n(world - arm - SIDE_TILT)},
             "arm_f": {"r": [0, 25, 35, -10, -35, -15][f]},
             role["legs"][0]: {"r": [0, 5, 8, -12, -18, -8][f]},
             role["legs"][1]: {"r": [0, -4, -6, 10, 14, 6][f]}}
        z = {"weapon": [5, 1, 1, 9, 9, 9][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    arm = [0, 110, 160, 70, -60, -20][f]              # giơ tay cầm qua phía ngoài lên trên đầu rồi bổ xuống trước thân
    world = [0, 50, -10, 110, 130, 100][f]
    fs = [1, 1, 1, 0.95, 0.9, 0.95][f]               # rìu chĩa về phía camera / ra xa -> ngắn lại
    b = {"body": {"r": [0, -3, -5, 3, 6, 2][f] * o, "sy": [1, 1.01, 1.03, 0.99, 0.95, 1][f],
                  "y": [0, -0.5, -1, 0, 1, 0][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": _n(world - arm) * o, "sy": fs},
         role["other"]: {"r": [0, 10, 15, 5, -10, 0][f] * -o},
         "head": {"r": [0, -2, -3, 2, 4, 1][f] * o}}
    if role["dir"] == "down":
        z = {"weapon": [2, 2, 2, 8, 8, 8][f], role["hold"]: [3, 3, 3, 9, 9, 9][f]}
    else:   # quay lưng: bổ ra xa camera -> rìu khuất sau thân khi trúng
        z = {"weapon": [2, 2, 2, 1, 1, 1][f]}
    return {"bones": b, "z": z}


def die_(f, n, role):
    fr = die(f, n, role)
    if role["dir"] == "side":
        # tay gần duỗi dọc thân khi nằm (không chĩa xuống đất) -> rìu nằm trên người, không tràn đáy ô
        arm = [0, 20, 30, 25, 10, 10][f]
        drop = [0, 0.3, 0.6, 0.9, 1, 1][f]
        fr["bones"]["arm_n"] = {"r": arm}
        fr["bones"]["weapon"] = {"r": drop * (-arm - SIDE_TILT)}
    else:
        # down / up: tay cầm buông xuôi dọc thân, vũ khí song song thân -> khi ngã nằm dọc theo người
        # (bản gốc dùng chung với hero: tay giơ ra 50° nên vũ khí chĩa lên trời như vẫn còn cầm)
        o = role["out"]
        k = [0, 0.3, 0.6, 0.9, 1, 1][f]
        fr["bones"][role["hold"]] = {"r": (1 - k) * fr["bones"][role["hold"]]["r"] + k * 6 * o}
        fr["bones"]["weapon"] = {"r": -k * 6 * o}
    return fr


ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die_),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
