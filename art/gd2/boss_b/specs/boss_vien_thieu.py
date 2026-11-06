"""
Spec rig — boss_vien_thieu (Viên Thiệu, chủ Hà Bắc; khớp npc_vien_thieu; ô 256, cao ~200 px). Toạ độ theo ảnh gốc đã tách nền
art/gd2/boss_b/work/rgba/vth_<dir>_v1.png (896×1200). Dựa trên spec boss_vien_thuat (cùng nhánh). Kiếm = kiếm báu vt_sword_v1.

Góc (Godot, y xuống): dương = chiều kim đồng hồ. Góc "thế giới" của kiếm W: 0 = mũi kiếm hướng lên, 90 = sang phải,
180 = xuống. Kiếm là con của tay: r_kiếm = W - r_tay + TILT*o (down/up), W - r_tay - SIDE_TILT (side).
Hàng skill = PHÁT LỆNH: giơ kiếm hiệu lệnh, frame 5 chém kiếm chỉ ra trước (phát lệnh).
"""

from pathlib import Path

B = Path(__file__).resolve().parents[1]          # art/gd2/boss_b/
RGBA = B / "work/rgba"
SWORD = str(RGBA / "vt_sword_v1.png")
CODE = "boss_vien_thieu"
SW_H, SW_GRIP = 0.42, 0.755                      # kiếm báu dài 0.42 chiều cao boss, cầm giữa chuôi quấn đỏ
TILT = 150
SIDE_TILT = 110

DOWN = {
    "src": str(RGBA / "vth_down_v1.png"),
    "feet_x": 455,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (455, 1118)),
        "body": ("root", (455, 960)),
        "head": ("body", (450, 560)),
        "arm_l": ("body", (290, 680)),
        "arm_r": ("body", (610, 680)),
        "weapon": ("arm_l", (165, 790)),
        "leg_l": ("root", (365, 1015)),
        "leg_r": ("root", (548, 1025)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(298, 68), (637, 68), (637, 522), (560, 522), (500, 578), (470, 594), (410, 594), (380, 545),
                  (330, 527), (298, 522)]},
        {"name": "arm_l", "bone": "arm_l", "z": 5,
         "poly": [(102, 732), (200, 698), (250, 678), (305, 688), (312, 740), (250, 792), (218, 845), (102, 845)]},
        {"name": "arm_r", "bone": "arm_r", "z": 5,
         "poly": [(588, 688), (645, 678), (700, 698), (818, 735), (818, 855), (705, 855), (660, 792), (586, 740)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(303, 1018), (427, 1018), (427, 1102), (303, 1102)]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(493, 1025), (602, 1025), (602, 1127), (493, 1127)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(360, 500), (560, 500), (560, 610), (360, 610)], "inpaint": True},
                   {"poly": [(238, 688), (322, 688), (322, 805), (238, 805)], "inpaint": True},
                   {"poly": [(578, 688), (662, 688), (662, 805), (578, 805)], "inpaint": True},
                   {"poly": [(320, 990), (420, 990), (420, 1030), (320, 1030)], "inpaint": True},
                   {"poly": [(505, 1000), (595, 1000), (595, 1040), (505, 1040)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "pads": {}},
}

UP = {
    "src": str(RGBA / "vth_up_v1.png"),
    "feet_x": 470,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (470, 1115)),
        "body": ("root", (470, 960)),
        "head": ("body", (455, 520)),
        "arm_l": ("body", (275, 690)),
        "arm_r": ("body", (630, 690)),
        "weapon": ("arm_r", (735, 820)),
        "leg_l": ("root", (375, 1055)),
        "leg_r": ("root", (570, 1055)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(298, 68), (632, 68), (632, 470), (600, 482), (562, 517), (450, 532), (378, 517), (330, 472), (298, 470)]},
        {"name": "arm_l", "bone": "arm_l", "z": 2,
         "poly": [(176, 700), (240, 662), (302, 678), (302, 722), (266, 792), (252, 858), (176, 858)]},
        {"name": "arm_r", "bone": "arm_r", "z": 2,
         "poly": [(598, 678), (660, 662), (722, 700), (768, 858), (692, 858), (678, 792), (598, 722)]},
        {"name": "leg_l", "bone": "leg_l", "z": 0,
         "poly": [(323, 1058), (427, 1058), (427, 1120), (323, 1120)]},
        {"name": "leg_r", "bone": "leg_r", "z": 0,
         "poly": [(508, 1055), (632, 1055), (632, 1122), (508, 1122)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(370, 490), (540, 490), (540, 565), (370, 565)], "inpaint": True},
                   {"poly": [(254, 690), (302, 690), (302, 822), (240, 822)], "inpaint": True},
                   {"poly": [(598, 690), (648, 690), (662, 822), (598, 822)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 1, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "pads": {}},
}

SIDE = {
    "src": str(RGBA / "vth_side_v1.png"),
    "feet_x": 480,
    "leg_squeeze": 0.15,
    "bones": {
        "root": (None, (480, 1112)),
        "body": ("root", (470, 960)),
        "head": ("body", (470, 520)),
        "arm_f": ("body", (385, 645)),     # tay xa (sau thân)
        "arm_n": ("body", (375, 640)),     # tay gần, cầm kiếm
        "weapon": ("arm_n", (375, 878)),
        "leg_b": ("root", (360, 1025)),
        "leg_f": ("root", (575, 1035)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(288, 78), (627, 78), (627, 582), (560, 582), (510, 547), (470, 502), (400, 482), (330, 482),
                  (300, 420)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(283, 640), (420, 618), (442, 700), (428, 830), (428, 922), (318, 922), (298, 830), (293, 720)]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(293, 1025), (422, 1025), (422, 1117), (293, 1117)]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(513, 1035), (662, 1035), (662, 1117), (513, 1117)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(290, 620), (452, 620), (452, 932), (290, 932)], "inpaint": True},
                   {"poly": [(420, 470), (600, 470), (600, 582), (420, 582)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": SIDE_TILT},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"), "pads": {}},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


# ------------------------------------------------------------------ animation

def _wpn(role, W, A):
    if role["dir"] == "side":
        return W - A - SIDE_TILT
    return W - A + TILT * role["out"]


def _hv(role, hold, other, W):
    o = role["out"]
    A = hold * o
    return {role["hold"]: {"r": A}, role["other"]: {"r": -other * o}, "weapon": {"r": _wpn(role, W * o, A)}}


def _tails(b, role, r):
    return b          # Viên Thuật không có đuôi khăn


def idle(f, n, role):
    bob = [0, -1.5, -3, -1.5][f]
    sw = [0, 1, 2, 1][f]
    tl = [0, 3, 6, 3][f]
    if role["dir"] == "side":
        b = {"body": {"y": bob}, "head": {"y": [0, 0, -0.5, 0][f]}, "arm_n": {"r": sw}, "arm_f": {"r": -sw}}
        return {"bones": _tails(b, role, tl)}
    b = {"body": {"y": bob, "sx": [1, 1.005, 1.01, 1.005][f]}, "head": {"y": [0, 0, -0.5, 0][f]}}
    o = role["out"]
    b[role["hold"]] = {"r": sw * o}
    b[role["other"]] = {"r": -sw * o}
    return {"bones": _tails(b, role, -tl)}


def walk(f, n, role):
    import math
    s = math.sin(2 * math.pi * f / n)
    if role["dir"] == "side":
        b = {"body": {"y": -3 * abs(s), "r": 1.2 * s}, "head": {"y": 0.5 * s},
             "leg_f": {"x": 6 * s, "y": -3 * max(0.0, s)}, "leg_b": {"x": -6 * s, "y": -3 * max(0.0, -s)},
             "arm_n": {"r": 10 * s}, "arm_f": {"r": -10 * s}}
        b["weapon"] = {"r": -0.5 * b["arm_n"]["r"]}
        return {"bones": _tails(b, role, 4 + 4 * s)}
    fl, fr = max(0.0, s), max(0.0, -s)
    b = {"body": {"y": -3 * abs(s), "r": 1.2 * s}, "head": {"y": 0.5 * s},
         "leg_l": {"y": -6 * fl}, "leg_r": {"y": -6 * fr},
         "arm_l": {"r": 6 * fr - 3 * fl, "y": 1 * fr - 1.5 * fl},
         "arm_r": {"r": -(6 * fl - 3 * fr), "y": 1 * fl - 1.5 * fr}}
    b["weapon"] = {"r": -0.6 * b[role["hold"]]["r"]}
    return {"bones": _tails(b, role, -4 * s)}


def attack(f, n, role):
    # 0 thủ thế · 1-2 vung kiếm lên cao · 3 chém xuống · 4 TRÚNG ĐÒN (vươn xa nhất) · 5 thu về
    if role["dir"] == "side":
        A = [0, 60, 130, -10, -45, -20][f]
        W = [SIDE_TILT, 15, 10, 80, 120, 110][f]
        b = {"body": {"r": [0, -5, -8, 3, 5, 2][f], "x": [0, -2, -4, 1, 2, 0][f],
                      "sy": [1, 0.97, 0.96, 1.02, 1.03, 1][f]},
             "head": {"r": [0, -3, -5, 2, 4, 1][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 15, 25, -15, -30, -10][f]},
             "leg_f": {"x": [0, 0, -2, 3, 5, 2][f]}, "leg_b": {"x": [0, 1, 2, -2, -4, -1][f]}}
        return {"bones": _tails(b, role, [0, 8, 12, -6, -10, -2][f]), "z": {"weapon": [4, 4, 4, 9, 9, 9][f]}}
    hold = [0, 25, 160, 60, 20, 12][f]
    W = [-TILT, 10, -5, 120, 195, 160][f]
    b = _hv(role, hold, [0, 15, 30, 10, -10, 0][f], W)
    b[role["hold"]]["sy"] = [1, 1, 0.95, 0.95, 0.9, 0.95][f]
    b["weapon"]["sy"] = [1, 0.95, 0.8, 0.9, 0.8, 0.9][f]
    o = role["out"]
    b["body"] = {"r": [0, -3, -5, 3, 4, 1][f] * o, "sy": [1, 0.97, 1.03, 0.98, 0.95, 0.98][f],
                 "sx": [1, 1, 0.98, 1.01, 1.03, 1.01][f], "y": [0, 1, -2, 1, 3, 1][f]}
    b["head"] = {"r": [0, -2, -3, 2, 3, 1][f] * o, "y": [0, 0, -1, 1, 2, 0][f]}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 9, 9, 9][f], role["hold"]: [5, 5, 5, 10, 10, 10][f]}
    return {"bones": _tails(b, role, [0, -5, -10, 6, 8, 2][f] * o), "z": z}


def hurt(f, n, role):
    if role["dir"] == "side":
        b = {"body": {"r": [-8, -4][f], "x": [-4, -2][f], "sy": [0.94, 0.98][f]},
             "head": {"r": [-8, -3][f]}, "arm_n": {"r": [20, 10][f]}, "arm_f": {"r": [15, 8][f]}}
        return {"bones": _tails(b, role, [12, 6][f])}
    o = role["out"]
    b = {"body": {"y": [-3, -1][f], "sx": [1.05, 1.02][f], "sy": [0.93, 0.97][f]},
         "head": {"r": [5 * o, 2 * o][f], "y": [-2, 0][f]}}
    b[role["hold"]] = {"r": [12, 6][f] * o}
    b[role["other"]] = {"r": -[18, 8][f] * o}
    b["weapon"] = {"r": -[22, 10][f] * o}
    return {"bones": _tails(b, role, [-10, -5][f])}


def die(f, n, role):
    # loạng choạng → khuỵu → đổ nghiêng → nằm (giữ frame cuối); kiếm rời tay, nằm ngang
    if role["dir"] == "side":
        lift = 96
        arm = [0, 20, 40, 60, 70, 70][f]
        rr = [0, -6, -22, -50, -86, -90][f]
        b = {"root": {"r": rr, "x": [0, 4, 24, 60, 98, 98][f],
                      "y": [0, 0, -lift / 5, -lift / 1.6, -lift, -lift][f], "sy": [1, 0.97, 1, 1, 0.96, 1][f]},
             "arm_n": {"r": arm}, "arm_f": {"r": [0, 15, 30, 45, 55, 55][f]},
             "weapon": {"r": [0, 0.3, 0.6, 0.9, 1, 1][f] * (90 - rr - arm - SIDE_TILT)}}
        return {"bones": _tails(b, role, [0, 6, 12, 18, 20, 20][f])}
    lift = 72
    o = role["out"]
    rr = [0, -5, 18, 50, 86, 90][f] * o
    b = {"root": {"r": rr, "x": [0, 2, -24, -60, -98, -98][f] * o,
                  "y": [0, 0, -lift / 5, -lift / 1.6, -lift, -lift][f], "sy": [1, 0.97, 1, 1, 0.96, 1][f]}}
    arm = [0, 5, 20, 40, 50, 50][f]
    b[role["hold"]] = {"r": arm * o}
    b[role["other"]] = {"r": -[0, 10, -5, -20, -30, -30][f] * o}
    b["weapon"] = {"r": [-150, -170, -175, -100, -90, -90][f] * o - rr - arm * o + TILT * o}   # góc thế giới kiếm rơi
    return {"bones": _tails(b, role, [0, -4, -8, -12, -14, -14][f] * o)}


def skill(f, n, role):
    # PHÁT LỆNH: 0 thủ thế · 1-2 giơ kiếm hiệu lệnh lên cao · 3-4 giữ kiếm chỉ trời, lấy thế
    # · 5 PHÁT LỆNH: chém kiếm chỉ thẳng ra trước (client gọi quân / phát hiệu ở frame này) · 6 giữ · 7 thu về
    shake = [0, 0, 0, 1, -1, 0, 0, 0][f]
    if role["dir"] == "side":
        A = [0, 70, 145, 148, 145, -80, -78, -10][f]
        W = [SIDE_TILT, 20, 0, 0, 0, 90, 92, 120][f]
        b = {"body": {"x": shake + [0, 0, -1, -1, -1, 3, 3, 0][f], "r": [0, -2, -5, -5, -5, 5, 4, 1][f],
                      "sy": [1, 1.01, 1.03, 1.03, 1.03, 0.97, 0.98, 1][f]},
             "head": {"r": [0, -3, -7, -7, -7, 4, 3, 0][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 10, 20, 20, 20, -20, -20, 0][f]},
             "leg_f": {"x": [0, 0, 0, 0, 0, 5, 5, 1][f]}, "leg_b": {"x": [0, 0, 0, 0, 0, -3, -3, 0][f]}}
        return {"bones": b, "z": {"weapon": [4, 4, 4, 4, 4, 9, 9, 4][f]}}
    o = role["out"]
    hold = [0, 60, 120, 125, 122, 85, 85, 10][f]
    W = [-TILT, -30, -18, -15, -18, -95, -95, -148][f]
    other = [0, 10, 20, 25, 25, 15, 15, 5][f]
    b = _hv(role, hold, other, W)
    b["body"] = {"x": shake, "sy": [1, 1.01, 1.03, 1.03, 1.03, 0.97, 0.98, 1][f],
                 "r": [0, 0, -1, -1, -1, 2, 2, 0][f] * o, "y": [0, 0, -1, -1, -1, 1, 1, 0][f]}
    b["head"] = {"y": [0, 0, -1, -1, -1, 1, 1, 0][f], "r": [0, 0, 0, 0, 0, 2, 2, 0][f] * o}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 4, 4, 9, 9, 4][f], role["hold"]: [5, 5, 5, 5, 5, 10, 10, 5][f]}
    return {"bones": b, "z": z}


# Thứ tự hàng khớp BOSS_ROWS trong client/scripts/sprite_sheet.gd
ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die),
    "skill": (8, 10, False, skill),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
