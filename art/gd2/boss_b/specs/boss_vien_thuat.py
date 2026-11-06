"""
Spec rig — boss_vien_thuat (Viên Thuật ngụy đế; ô 256, cao ~200 px). Toạ độ theo ảnh gốc đã tách nền
art/gd2/boss_b/work/rgba/vt_<dir>_v1*.png (896×1200). Dựa trên spec boss_truong_giac (art/gd2/boss/specs).

Góc (Godot, y xuống): dương = chiều kim đồng hồ. Góc "thế giới" của kiếm W: 0 = mũi kiếm hướng lên, 90 = sang phải,
180 = xuống. Kiếm là con của tay: r_kiếm = W - r_tay + TILT*o (down/up), W - r_tay - SIDE_TILT (side).
Hàng skill = GỌI CẤM VỆ: giơ kiếm báu, ưỡn ngực, hai tay giơ cao hô (frame 5) — lính cấm vệ do client gọi ra.
"""

from pathlib import Path

B = Path(__file__).resolve().parents[1]          # art/gd2/boss_b/
RGBA = B / "work/rgba"
SWORD = str(RGBA / "vt_sword_v1.png")
CODE = "boss_vien_thuat"
SW_H, SW_GRIP = 0.42, 0.755                      # kiếm báu dài 0.42 chiều cao boss, cầm giữa chuôi quấn đỏ
TILT = 150
SIDE_TILT = 110

DOWN = {
    "src": str(RGBA / "vt_down_v1.png"),
    "feet_x": 440,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (440, 1105)),
        "body": ("root", (440, 960)),
        "head": ("body", (440, 470)),
        "arm_l": ("body", (255, 520)),
        "arm_r": ("body", (640, 520)),
        "weapon": ("arm_l", (60, 700)),
        "leg_l": ("root", (285, 1040)),
        "leg_r": ("root", (575, 1055)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(195, 95), (705, 95), (705, 385), (588, 385), (575, 435), (530, 470), (455, 520), (395, 520),
                  (345, 475), (305, 430), (298, 385), (195, 385)]},
        {"name": "arm_l", "bone": "arm_l", "z": 5,
         "poly": [(5, 560), (150, 470), (258, 465), (268, 530), (215, 600), (185, 670), (150, 830), (5, 830)]},
        {"name": "arm_r", "bone": "arm_r", "z": 5,
         "poly": [(635, 465), (745, 470), (893, 560), (893, 855), (735, 855), (708, 670), (680, 600), (628, 530)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(215, 1035), (350, 1035), (350, 1088), (215, 1088)]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(518, 1050), (632, 1050), (632, 1112), (518, 1112)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(305, 400), (585, 400), (585, 530), (305, 530)], "inpaint": True},
                   {"poly": [(175, 480), (265, 480), (265, 730), (195, 730)], "inpaint": True},
                   {"poly": [(630, 480), (720, 480), (700, 730), (635, 730)], "inpaint": True},
                   {"poly": [(235, 990), (350, 990), (350, 1045), (235, 1045)], "inpaint": True},
                   {"poly": [(525, 1000), (625, 1000), (625, 1058), (525, 1058)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "pads": {}},
}

UP = {
    "src": str(RGBA / "vt_up_v1.png"),
    "feet_x": 450,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (450, 1105)),
        "body": ("root", (450, 960)),
        "head": ("body", (450, 400)),
        "arm_l": ("body", (270, 500)),
        "arm_r": ("body", (625, 500)),
        "weapon": ("arm_r", (850, 715)),
        "leg_l": ("root", (300, 1040)),
        "leg_r": ("root", (595, 1040)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(195, 95), (705, 95), (705, 385), (588, 385), (565, 408), (335, 408), (312, 385), (195, 385)]},
        {"name": "arm_l", "bone": "arm_l", "z": 2,
         "poly": [(15, 560), (150, 445), (292, 465), (292, 525), (205, 685), (165, 808), (15, 808)]},
        {"name": "arm_r", "bone": "arm_r", "z": 2,
         "poly": [(604, 465), (745, 445), (885, 560), (885, 808), (735, 808), (695, 685), (604, 525)]},
        {"name": "leg_l", "bone": "leg_l", "z": 0,
         "poly": [(230, 1040), (370, 1040), (370, 1108), (230, 1108)]},
        {"name": "leg_r", "bone": "leg_r", "z": 0,
         "poly": [(525, 1040), (665, 1040), (665, 1110), (525, 1110)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(330, 380), (570, 380), (570, 470), (330, 470)], "inpaint": True},
                   {"poly": [(195, 470), (300, 470), (300, 730), (225, 730)], "inpaint": True},
                   {"poly": [(600, 470), (705, 470), (675, 730), (600, 730)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 1, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "pads": {}},
}

SIDE = {
    "src": str(RGBA / "vt_side_v1h.png"),
    "feet_x": 460,
    "leg_squeeze": 0.15,
    "bones": {
        "root": (None, (460, 1115)),
        "body": ("root", (450, 960)),
        "head": ("body", (450, 380)),
        "arm_f": ("body", (405, 525)),     # tay xa (sau thân)
        "arm_n": ("body", (395, 520)),     # tay gần, cầm kiếm
        "weapon": ("arm_n", (420, 885)),
        "leg_b": ("root", (330, 1030)),
        "leg_f": ("root", (575, 1045)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(245, 55), (645, 55), (645, 455), (562, 455), (522, 420), (470, 395), (400, 368), (345, 360),
                  (330, 312), (245, 312)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(300, 520), (380, 458), (442, 470), (462, 560), (472, 760), (492, 840), (498, 928), (345, 928),
                  (222, 862), (240, 760), (280, 640)]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(250, 1035), (420, 1035), (420, 1110), (250, 1110)]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(485, 1045), (672, 1045), (672, 1122), (485, 1122)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(222, 470), (468, 470), (500, 945), (222, 945)], "inpaint": True},
                   {"poly": [(400, 360), (560, 360), (560, 460), (400, 460)], "inpaint": True}]},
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
    # GỌI CẤM VỆ: 0 thủ thế · 1-2 giơ kiếm báu lên cao · 3-4 ưỡn ngực, tay kia dang ra (lấy hơi)
    # · 5 HÔ GỌI: hai tay giơ cao, ngửa đầu, thân phình (client gọi lính cấm vệ ở frame này) · 6 giữ · 7 thu về
    shake = [0, 0, 0, 0, 0, 1.5, -1.5, 0][f]
    if role["dir"] == "side":
        A = [0, 70, 140, 145, 145, 168, 165, 20][f]
        W = [SIDE_TILT, 30, 10, 5, 5, 0, 0, 100][f]
        b = {"body": {"x": shake, "r": [0, -2, -4, -7, -8, -10, -9, -1][f],
                      "sy": [1, 1.01, 1.02, 1.04, 1.05, 1.03, 1.03, 1][f], "sx": [1, 1, 1, 1.02, 1.03, 1.02, 1.02, 1][f]},
             "head": {"r": [0, -3, -6, -8, -9, -14, -13, -1][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 10, 20, 50, 55, 150, 145, 10][f]}}
        return {"bones": b, "z": {"weapon": [4, 4, 4, 4, 4, 4, 4, 4][f]}}
    o = role["out"]
    hold = [0, 50, 95, 105, 105, 118, 116, 10][f]
    W = [-TILT, -10, -25, -28, -28, -25, -25, -150][f]
    other = [0, 10, 25, 50, 55, 105, 100, 10][f]
    b = _hv(role, hold, other, W)
    b["body"] = {"x": shake, "sy": [1, 1.01, 1.02, 1.04, 1.05, 1.03, 1.03, 1][f],
                 "sx": [1, 1, 1, 1.02, 1.03, 1.02, 1.02, 1][f], "y": [0, 0, 0, 0, 0, 0, 0, 0][f]}
    b["head"] = {"y": [0, 0, -1, -1, -1, -2, -2, 0][f]}
    return {"bones": b, "z": {}}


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
