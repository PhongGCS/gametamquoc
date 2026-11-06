"""
Spec rig — boss_truong_giac (Trương Giác, Thiên Công Tướng Quân; ô 256, cao ~200 px). Toạ độ theo ảnh gốc đã tách nền
art/gd2/boss/work/rgba/tg_<dir>_v1*.png (896×1200). Dựa trên spec boss_trinh_vien_chi (art/boss/specs).

Góc (Godot, y xuống): dương = chiều kim đồng hồ. Góc "thế giới" của kiếm W: 0 = mũi kiếm hướng lên, 90 = sang phải,
180 = xuống. Kiếm là con của tay: r_kiếm = W - r_tay + TILT*o (down/up), W - r_tay - SIDE_TILT (side).
Down/up: góc ghi cho tay cầm bên trái màn hình (o = +1), nhân o để lật cho hướng up.
Hàng skill = GỌI SÉT: giơ kiếm, niệm chú, chĩa kiếm xuống — tia sét là VFX riêng `fx_boss_loi_kich` (phát ở frame 5).
"""

from pathlib import Path

B = Path(__file__).resolve().parents[1]          # art/gd2/boss/
RGBA = B / "work/rgba"
SWORD = str(RGBA / "tg_sword_v1.png")
CODE = "boss_truong_giac"
SW_H, SW_GRIP = 0.44, 0.79                       # kiếm dài 0.44 chiều cao boss, cầm ở chuôi quấn đỏ
TILT = 150                                        # down/up: lúc nghỉ mũi kiếm chĩa xuống-ra ngoài (W = -150)
SIDE_TILT = 110                                   # ngang: mũi kiếm chĩa ra trước, hơi xuống

DOWN = {
    "src": str(RGBA / "tg_down_v1.png"),
    "feet_x": 440,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (440, 1110)),
        "body": ("root", (440, 960)),
        "head": ("body", (420, 470)),
        "tails": ("head", (585, 300)),
        "arm_l": ("body", (262, 520)),
        "arm_r": ("body", (600, 520)),
        "weapon": ("arm_l", (75, 640)),
        "leg_l": ("root", (285, 1040)),
        "leg_r": ("root", (565, 1055)),
    },
    "parts": [
        {"name": "tails", "bone": "tails", "z": 7,
         "poly": [(578, 245), (830, 245), (830, 445), (600, 445), (578, 340)]},
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(250, 45), (578, 45), (578, 440), (545, 455), (520, 520), (470, 600), (410, 645), (340, 575),
                  (312, 480), (282, 450), (255, 380)]},
        {"name": "arm_l", "bone": "arm_l", "z": 5,
         "poly": [(15, 505), (245, 458), (272, 560), (252, 700), (222, 840), (15, 840)]},
        {"name": "arm_r", "bone": "arm_r", "z": 5,
         "poly": [(585, 456), (885, 510), (885, 850), (668, 850), (615, 700), (597, 560)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(210, 1048), (365, 1048), (365, 1105), (210, 1105)]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(510, 1058), (630, 1058), (630, 1135), (510, 1135)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(300, 440), (545, 440), (545, 650), (300, 650)], "inpaint": True},
                   {"poly": [(190, 470), (285, 470), (285, 720), (225, 720)], "inpaint": True},
                   {"poly": [(578, 470), (670, 470), (650, 720), (590, 720)], "inpaint": True},
                   {"poly": [(230, 1000), (360, 1000), (360, 1060), (230, 1060)], "inpaint": True},
                   {"poly": [(515, 1010), (625, 1010), (625, 1065), (515, 1065)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "pads": {}},
}

UP = {
    "src": str(RGBA / "tg_up_v1.png"),
    "feet_x": 455,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (455, 1110)),
        "body": ("root", (455, 960)),
        "head": ("body", (450, 420)),
        "arm_l": ("body", (268, 520)),
        "arm_r": ("body", (635, 520)),
        "weapon": ("arm_r", (835, 650)),
        "leg_l": ("root", (310, 1050)),
        "leg_r": ("root", (575, 1060)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(285, 50), (620, 50), (620, 440), (478, 445), (478, 540), (425, 545), (398, 455), (380, 585),
                  (320, 585), (300, 445)]},
        {"name": "arm_l", "bone": "arm_l", "z": 2,
         "poly": [(25, 520), (250, 452), (288, 560), (276, 700), (252, 825), (25, 825)]},
        {"name": "arm_r", "bone": "arm_r", "z": 2,
         "poly": [(640, 452), (875, 535), (875, 845), (690, 845), (615, 700), (605, 560)]},
        {"name": "leg_l", "bone": "leg_l", "z": 0,
         "poly": [(262, 1050), (358, 1050), (358, 1105), (262, 1105)]},
        {"name": "leg_r", "bone": "leg_r", "z": 0,
         "poly": [(500, 1055), (650, 1055), (650, 1125), (500, 1125)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(330, 400), (600, 400), (600, 600), (330, 600)], "inpaint": True},
                   {"poly": [(200, 470), (295, 470), (295, 720), (240, 720)], "inpaint": True},
                   {"poly": [(600, 470), (700, 470), (680, 720), (610, 720)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 1, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "pads": {}},
}

SIDE = {
    "src": str(RGBA / "tg_side_v1h.png"),
    "feet_x": 460,
    "leg_squeeze": 0.15,
    "bones": {
        "root": (None, (460, 1120)),
        "body": ("root", (450, 960)),
        "head": ("body", (440, 515)),
        "tails": ("head", (268, 350)),
        "arm_f": ("body", (405, 595)),     # tay xa (sau thân)
        "arm_n": ("body", (390, 590)),     # tay gần, cầm kiếm
        "weapon": ("arm_n", (402, 915)),
        "leg_b": ("root", (320, 1075)),
        "leg_f": ("root", (590, 1080)),
    },
    "parts": [
        {"name": "tails", "bone": "tails", "z": 7,
         "poly": [(65, 325), (262, 325), (262, 580), (65, 580)]},
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(262, 45), (660, 45), (660, 805), (595, 805), (555, 770), (500, 700), (458, 605), (440, 515),
                  (345, 505), (262, 505)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(298, 600), (335, 555), (428, 555), (447, 640), (465, 860), (455, 958), (338, 958), (258, 885),
                  (282, 720)]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(250, 1078), (405, 1078), (405, 1150), (250, 1150)]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(522, 1082), (670, 1082), (670, 1150), (522, 1150)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(250, 560), (455, 560), (455, 890), (250, 890)], "inpaint": True},
                   {"poly": [(440, 510), (625, 510), (625, 800), (440, 800)], "inpaint": True},
                   {"poly": [(330, 480), (450, 480), (450, 560), (330, 560)], "inpaint": True}]},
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
    if role["dir"] != "up":
        b["tails"] = {"r": r}
    return b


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
    # GỌI SÉT: 0 thủ thế · 1 giơ kiếm · 2 kiếm thẳng lên trời · 3-4 niệm chú (tay kia bắt quyết trước ngực, thân rung)
    # · 5 CHĨA KIẾM XUỐNG (sét đánh — VFX fx_boss_loi_kich) · 6 giữ · 7 thu về
    shake = [0, 0, 0, 1.5, -1.5, 0, 0, 0][f]
    if role["dir"] == "side":
        A = [0, 70, 150, 152, 150, -40, -35, -10][f]
        W = [SIDE_TILT, 20, 0, 0, 0, 105, 110, 125][f]
        b = {"body": {"x": shake, "r": [0, -3, -6, -6, -6, 6, 5, 1][f],
                      "sy": [1, 1.01, 1.04, 1.03, 1.04, 0.96, 0.97, 1][f]},
             "head": {"r": [0, -4, -10, -9, -11, 6, 5, 1][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 10, 20, -55, -60, 10, 8, 0][f]},
             "leg_f": {"x": [0, 0, 0, 0, 0, 4, 4, 1][f]}}
        z = {"weapon": [4, 4, 4, 4, 4, 9, 9, 4][f], "arm_f": [0, 0, 0, 7, 7, 0, 0, 0][f]}
        return {"bones": _tails(b, role, [0, 6, 12, 18, 10, 20, 14, 4][f]), "z": z}
    o = role["out"]
    hold = [0, 70, 150, 152, 150, 40, 35, 10][f]
    W = [-TILT, -25, -8, -6, -8, 150, 150, -148][f]
    other = [0, 10, 20, -30, -32, 25, 20, 5][f]
    b = _hv(role, hold, other, W)
    b[role["hold"]]["sy"] = [1, 1, 0.97, 0.97, 0.97, 0.92, 0.92, 1][f]
    b["weapon"]["sy"] = [1, 0.95, 1, 1, 1, 0.75, 0.75, 0.95][f]
    b["body"] = {"x": shake, "sy": [1, 1.01, 1.04, 1.03, 1.04, 0.95, 0.96, 1][f],
                 "y": [0, 0, -2, -2, -2, 2, 1, 0][f]}
    b["head"] = {"y": [0, 0, -2, -1, -2, 1, 1, 0][f], "r": [0, 0, 0, -2, 2, 0, 0, 0][f]}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 4, 4, 9, 9, 4][f], role["hold"]: [5, 5, 5, 5, 5, 10, 10, 5][f],
             role["other"]: [5, 5, 5, 9, 9, 5, 5, 5][f]}
    return {"bones": _tails(b, role, [0, -6, -12, -18, -10, -20, -14, -4][f] * o), "z": z}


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
