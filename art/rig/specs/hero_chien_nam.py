"""
Spec rig — hero_chien_nam (Mãnh Tướng nam). Toạ độ đa giác / điểm xoay theo ảnh gốc đã tách nền
(art/buoc2/work/rgba/chien_nam_<dir>_rig_v1.png, 896×1200). Giá trị animation tính bằng px ở 1x và độ.

Quy ước góc (Godot, trục y hướng xuống): dương = quay chiều kim đồng hồ.
Tay buông thẳng xuống: quay dương → bàn tay lệch sang TRÁI màn hình.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anims_common import _arms, _slide, anim_list  # noqa: E402

A = Path(__file__).resolve().parents[2]          # art/
RGBA = A / "buoc2/work/rgba"
GLAIVE = str(RGBA / "guandao_v1.png")
PICK = str(RGBA / "pickaxe_v1.png")
CODE = "hero_chien_nam"

# ------------------------------------------------------------------ bộ phận + xương

DOWN = {
    "src": str(RGBA / "chien_nam_down_rig_v1.png"),
    "feet_x": 522,
    "bones": {  # tên: (cha, điểm xoay trong ảnh gốc)
        "root": (None, (522, 1127)),
        "body": ("root", (520, 960)),
        "head": ("body", (515, 560)),
        "arm_l": ("body", (345, 668)),
        "arm_r": ("body", (700, 672)),
        "weapon": ("arm_l", (312, 852)),
        "tool": ("arm_l", (312, 852)),
        "leg_l": ("root", (430, 962)),
        "leg_r": ("root", (615, 975)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(280, 40), (830, 40), (830, 600), (700, 600), (645, 578), (622, 556), (560, 562),
                  (470, 564), (400, 550), (340, 532), (280, 520)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(262, 700), (300, 690), (384, 705), (384, 770), (376, 800), (372, 920), (262, 920)],
         "fills": [{"poly": [(300, 640), (392, 645), (386, 706), (296, 700)], "sample": (335, 712)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(660, 735), (745, 700), (785, 715), (785, 945), (675, 945), (668, 900), (658, 780)],
         "fills": [{"poly": [(662, 650), (752, 660), (748, 704), (662, 738)], "sample": (705, 728)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(352, 1000), (500, 1000), (500, 1145), (352, 1145)],
         "fills": [{"poly": [(392, 955), (472, 955), (472, 1004), (392, 1004)], "sample": (430, 1015)}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(552, 1020), (685, 1020), (685, 1145), (552, 1145)],
         "fills": [{"poly": [(578, 968), (655, 968), (655, 1024), (578, 1024)], "sample": (615, 1035)}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(440, 520), (600, 520), (600, 582), (440, 582)], "sample": (520, 578)}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": GLAIVE, "height_frac": 0.95, "grip_frac": 0.74},
        {"name": "tool", "bone": "tool", "z": 8, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

UP = {
    "src": str(RGBA / "chien_nam_up_rig_v1.png"),
    "feet_x": 458,
    "bones": {
        "root": (None, (458, 1127)),
        "body": ("root", (458, 960)),
        "head": ("body", (450, 548)),
        "arm_l": ("body", (240, 645)),
        "arm_r": ("body", (680, 645)),
        "weapon": ("arm_r", (738, 858)),
        "tool": ("arm_r", (738, 858)),
        "leg_l": ("root", (345, 962)),
        "leg_r": ("root", (570, 962)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(200, 40), (720, 40), (720, 515), (610, 535), (530, 548), (528, 608), (368, 608),
                  (365, 548), (300, 535), (200, 515)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(130, 720), (272, 735), (284, 780), (246, 822), (230, 918), (130, 918)],
         "fills": [{"poly": [(178, 640), (288, 652), (274, 738), (150, 722)], "sample": (215, 748)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(790, 720), (648, 735), (636, 780), (674, 822), (690, 918), (790, 918)],
         "fills": [{"poly": [(632, 652), (742, 640), (770, 722), (646, 738)], "sample": (705, 748)}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(268, 1000), (418, 1000), (418, 1145), (268, 1145)],
         "fills": [{"poly": [(305, 955), (390, 955), (390, 1004), (305, 1004)], "sample": (345, 1018)}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(498, 1000), (648, 1000), (648, 1145), (498, 1145)],
         "fills": [{"poly": [(528, 955), (615, 955), (615, 1004), (528, 1004)], "sample": (570, 1018)}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(372, 536), (528, 536), (528, 612), (372, 612)], "sample": (450, 650)}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": GLAIVE, "height_frac": 0.95, "grip_frac": 0.74,
         "flip": True},
        {"name": "tool", "bone": "tool", "z": 2, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

SIDE_TILT = -40   # hướng ngang: đao ngả ra sau 40° như tựa vai, lưỡi lộ rõ trên và sau vai

SIDE = {
    "src": str(RGBA / "chien_nam_side_rig_v1.png"),
    "feet_x": 506,
    "bones": {
        "root": (None, (506, 1123)),
        "body": ("root", (500, 950)),
        "head": ("body", (520, 556)),
        "arm_f": ("body", (425, 652)),     # tay xa (sau thân)
        "arm_n": ("body", (450, 652)),     # tay gần (trước thân), cầm vũ khí
        "weapon": ("arm_n", (462, 892)),
        "tool": ("arm_n", (462, 892)),
        "leg_b": ("root", (420, 952)),     # chân sau
        "leg_f": ("root", (575, 952)),     # chân trước
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(180, 60), (720, 60), (720, 540), (645, 548), (560, 562), (470, 562), (405, 545),
                  (345, 605), (180, 615)]},
        {"name": "pad", "bone": "body", "z": 7,
         "poly": [(340, 560), (525, 560), (540, 615), (515, 728), (345, 728)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(388, 728), (505, 728), (512, 850), (516, 948), (408, 948), (385, 850)],
         "fills": [{"poly": [(405, 640), (495, 640), (505, 730), (392, 730)], "sample": (440, 742)}]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(338, 1000), (488, 1000), (488, 1132), (338, 1132)],
         "fills": [{"poly": [(385, 945), (460, 945), (460, 1004), (385, 1004)], "sample": (420, 1015)}]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(518, 1000), (672, 1000), (672, 1118), (518, 1118)],
         "fills": [{"poly": [(545, 945), (615, 945), (615, 1004), (545, 1004)], "sample": (580, 1015)}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(388, 728), (508, 728), (508, 850), (388, 850)], "sample": (540, 800)},
                   {"poly": [(388, 850), (515, 850), (515, 948), (388, 948)], "sample": (372, 915)}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72, "offset": (0, 0)},
        {"name": "weapon", "bone": "weapon", "z": 5, "image": GLAIVE, "height_frac": 0.95, "grip_frac": 0.74,
         "bake_rot": SIDE_TILT},
        {"name": "tool", "bone": "tool", "z": 9, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "tilt": SIDE_TILT},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}

# Màu cho cặp chân ngồi khi cưỡi (hình dáng dùng chung: rig_build.RIDE_LEG_SHAPES)
RIDE_COLORS = {"pants": "#8C2A22", "boot": "#6B3A22"}   # quần đỏ sẫm, giày da nâu (theo ảnh gốc)

# ------------------------------------------------------------------ animation
# Mỗi hàm: (frame, số frame, role) -> {"bones": {bone: {r,x,y,sx,sy}}, "z": {...}, "vis": {...}}


def attack(f, n, role):
    # 0 thủ thế · 1-2 co về (anticipation) · 3 vung · 4 TRÚNG ĐÒN (duỗi mạnh nhất) · 5 thu về
    if role["dir"] == "side":
        arm = [0, 55, 80, -20, -45, -25][f]          # dương = ra sau, âm = ra trước
        world = [0, 15, 20, 95, 118, 80][f]           # góc thế giới vũ khí (90 = mũi chĩa sang phải)
        wpn = world - arm - SIDE_TILT
        body = [0, -4, -7, 3, 6, 2][f]
        bx = [0, -1.5, -3, 0, -1, 0][f]
        b = {"body": {"r": body, "x": bx, "sy": [1, 0.97, 0.95, 1.02, 1.04, 1][f]},
             "arm_n": {"r": arm}, "weapon": {"r": wpn, **_slide([0, 0, 0, 14, 22, 12][f], wpn)},
             "arm_f": {"r": [0, 20, 30, -20, -45, -20][f]},
             role["legs"][0]: {"r": [0, 5, 8, -12, -20, -8][f]},
             role["legs"][1]: {"r": [0, -4, -6, 10, 16, 6][f]}}
        z = {"weapon": [5, 5, 5, 9, 9, 9][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    arm = [0, 45, 75, -20, -65, -25][f]               # vung tay cầm qua trước thân
    wpn = [0, -35, -55, 60, 105, 45][f]
    b = {"body": {"r": [0, -4, -6, 4, 7, 2][f] * o, "sy": [1, 0.97, 0.95, 1.02, 1.05, 1][f],
                  "y": [0, 0.5, 1, -0.5, -1, 0][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": wpn * o},
         role["other"]: {"r": [0, 10, 15, 5, -10, 0][f] * -o},
         "head": {"r": [0, -2, -3, 2, 4, 1][f] * o}}
    front = role["dir"] == "down"
    z = {}
    if front:
        z = {"weapon": [2, 2, 2, 8, 8, 8][f], role["hold"]: [3, 3, 3, 9, 9, 9][f]}
    return {"bones": b, "z": z}


def cast(f, n, role):
    # giơ đao lên cao, thân vươn lên (game có thể thêm hào quang)
    if role["dir"] == "side":
        arm = [0, -50, -120, -130, -120, -45][f]
        wpn = [0, 40, 90, 95, 90, 35][f] - SIDE_TILT * 0
        b = {"body": {"y": [0, -1, -2, -3, -2, -1][f], "sy": [1, 1.02, 1.04, 1.05, 1.04, 1.01][f]},
             "arm_n": {"r": arm}, "weapon": {"r": wpn}, "arm_f": {"r": [0, -30, -60, -70, -60, -25][f]},
             "head": {"r": [0, -3, -6, -7, -6, -2][f]}}
        return {"bones": b, "z": {"weapon": [5, 9, 9, 9, 9, 5][f], "arm_n": [6, 10, 10, 10, 10, 6][f]}}
    o = role["out"]
    arm = [0, 50, 80, 85, 80, 40][f]
    wpn = [0, -45, -65, -70, -65, -35][f]           # thế giới: đao nghiêng qua đầu, không lố ô
    b = {"body": {"y": [0, -1, -2, -3, -2, -1][f], "sy": [1, 1.02, 1.04, 1.05, 1.04, 1.01][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": wpn * o},
         role["other"]: {"r": -[0, 40, 110, 120, 110, 35][f] * o},
         "head": {"y": [0, -0.5, -1, -1, -1, 0][f]}}
    return {"bones": b}



ANIM_LIST = anim_list(attack, cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
