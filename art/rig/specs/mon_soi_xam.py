"""
Spec rig — mon_soi_xam (Sói Xám, rig 4 chân). Ảnh gốc đã tách nền: art/mon/work/rgba/soi_xam_<dir>_v1.png
(side = ảnh chuẩn Bước 1). Cao ~60 px, dài ~85 px trong ô 128 (STYLE_GUIDE §3).
Hàng (MON_ROWS): idle 4 · walk 6 (chạy nước kiệu) · attack 6 (vồ cắn, 12 fps, frame 4 trúng) · hurt 2 · die 6.

Bài học từ thỏ: chân / đuôi đặt SAU thân (thân tô bù chỗ gốc), đầu không vẽ nét viền cắt (cut_outline False)
và thân tô bù dưới cổ -> khi xoay không lộ vạch tối.
"""

import math
from pathlib import Path

RGBA = Path(__file__).resolve().parents[2] / "mon/work/rgba"
CODE = "mon_soi_xam"
H = 60

_INP = lambda poly: {"poly": poly, "inpaint": True}  # noqa: E731

SIDE = {
    "src": str(RGBA / "soi_xam_side_v1.png"), "feet_x": 590, "height_px": H,
    "bones": {
        "root": (None, (590, 813)), "body": ("root", (590, 813)),
        "head": ("body", (790, 450)), "tail": ("body", (335, 450)),
        "hind_n": ("root", (340, 600)), "hind_f": ("root", (500, 605)),
        "front_f": ("root", (700, 610)), "front_n": ("root", (845, 640)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
         "poly": [(700, 80), (1115, 80), (1115, 505), (960, 500), (880, 472), (800, 472), (740, 442), (700, 380)]},
        {"name": "tail", "bone": "tail", "z": 1,
         "poly": [(55, 375), (345, 375), (332, 500), (312, 590), (282, 705), (55, 705)]},
        {"name": "hind_n", "bone": "hind_n", "z": 2, "poly": [(282, 585), (402, 585), (402, 815), (282, 815)]},
        {"name": "hind_f", "bone": "hind_f", "z": 1, "poly": [(428, 590), (572, 590), (572, 800), (428, 800)]},
        {"name": "front_f", "bone": "front_f", "z": 1, "poly": [(622, 595), (778, 605), (778, 820), (622, 820)]},
        {"name": "front_n", "bone": "front_n", "z": 2, "poly": [(780, 625), (920, 625), (920, 805), (780, 805)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(700, 300), (1000, 300), (1000, 560), (700, 560)]),
                   _INP([(282, 585), (920, 585), (920, 660), (282, 660)]),
                   _INP([(300, 375), (380, 375), (380, 600), (300, 600)])]},
    ],
    "role": {"dir": "side", "legs": ()},
}

DOWN = {
    "src": str(RGBA / "soi_xam_down_v1.png"), "feet_x": 512, "height_px": H,
    "bones": {
        "root": (None, (512, 907)), "body": ("root", (512, 907)),
        "head": ("body", (512, 540)), "tail": ("body", (340, 700)),
        "front_l": ("root", (410, 720)), "front_r": ("root", (620, 720)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
         "poly": [(285, 120), (740, 120), (740, 470), (640, 522), (580, 566), (440, 566), (380, 522), (285, 470)]},
        {"name": "tail", "bone": "tail", "z": 1, "poly": [(250, 645), (342, 645), (348, 780), (250, 780)]},
        {"name": "front_l", "bone": "front_l", "z": 2, "poly": [(335, 705), (472, 705), (472, 912), (335, 912)]},
        {"name": "front_r", "bone": "front_r", "z": 2, "poly": [(545, 705), (702, 705), (702, 912), (545, 912)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(330, 440), (700, 440), (700, 610), (330, 610)]),
                   _INP([(335, 690), (702, 690), (702, 770), (335, 770)]),
                   _INP([(330, 645), (360, 645), (360, 780), (330, 780)])]},
    ],
    "role": {"dir": "down", "legs": ()},
}

UP = {
    "src": str(RGBA / "soi_xam_up_v1.png"), "feet_x": 512, "height_px": H,
    "bones": {
        "root": (None, (512, 889)), "body": ("root", (512, 889)),
        "head": ("body", (512, 430)), "tail": ("body", (512, 545)),
        "hind_l": ("root", (410, 750)), "hind_r": ("root", (612, 750)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 4, "cut_outline": False,
         "poly": [(300, 120), (725, 120), (725, 462), (620, 432), (512, 422), (404, 432), (300, 462)]},
        {"name": "tail", "bone": "tail", "z": 5, "poly": [(436, 528), (590, 528), (590, 872), (436, 872)]},
        {"name": "hind_l", "bone": "hind_l", "z": 1, "poly": [(358, 735), (456, 735), (456, 896), (358, 896)]},
        {"name": "hind_r", "bone": "hind_r", "z": 1, "poly": [(566, 735), (664, 735), (664, 896), (566, 896)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(330, 380), (700, 380), (700, 500), (330, 500)]),
                   _INP([(436, 528), (590, 528), (590, 872), (436, 872)]),
                   _INP([(358, 720), (664, 720), (664, 790), (358, 790)])]},
    ],
    "role": {"dir": "up", "legs": ()},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


# ---------------- animation (px ở 1x, độ; góc dương = chiều kim đồng hồ) ----------------

def idle(f, n, role):
    d = role["dir"]
    b = {"body": {"sy": [1, 0.99, 0.98, 0.99][f], "sx": [1, 1.005, 1.01, 1.005][f]},
         "head": {"y": [0, 0.3, 0.6, 0.3][f], "r": [0, -1, -1.5, -1][f] if d == "side" else 0},
         "tail": {"r": [0, 4, 7, 4][f] * (1 if d != "up" else 0.6)}}
    return {"bones": b}


def walk(f, n, role):
    # Chạy nước kiệu: chân chéo đi cặp (sau gần + trước xa / sau xa + trước gần), thân nhún 1.5 px
    d = role["dir"]
    ph = 2 * math.pi * f / n
    s = math.sin(ph)
    b = {"body": {"y": -1.5 * abs(math.sin(ph))}, "root": {"y": 0},
         "head": {"y": 0.6 * math.sin(2 * ph), "r": 2 * s if d == "side" else 0},
         "tail": {"r": 10 * math.sin(ph + 1.2)}}
    if d == "side":
        a = 24
        b["hind_n"] = {"r": a * s}
        b["front_f"] = {"r": a * s}
        b["hind_f"] = {"r": -a * s}
        b["front_n"] = {"r": -a * s}
    else:
        legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
        fl, fr = max(0.0, s), max(0.0, -s)
        b[legs[0]] = {"y": -4 * fl, "sy": 1 - 0.12 * fl}
        b[legs[1]] = {"y": -4 * fr, "sy": 1 - 0.12 * fr}
        b["body"]["r"] = 1.5 * s
    return {"bones": b}


def attack(f, n, role):
    # Vồ cắn: hạ thấp lấy đà (1, 2) -> vồ tới, đầu chúi cắn (3 = TRÚNG) -> lùi về (4, 5)
    d = role["dir"]
    sy = [1, 0.9, 0.86, 1.06, 1.02, 1][f]
    b = {"body": {"sy": sy, "sx": 1 + (1 - sy) * 0.5}}
    if d == "side":
        b["root"] = {"x": [0, -3, -5, 12, 8, 2][f], "y": [0, 0, 0, -4, -1, 0][f]}
        b["body"]["r"] = [0, -3, -5, 6, 3, 0][f]
        b["head"] = {"r": [0, -6, -10, 14, 8, 2][f]}
        b["hind_n"] = {"r": [0, -8, -12, 30, 15, 0][f]}
        b["hind_f"] = {"r": [0, -6, -10, 26, 12, 0][f]}
        b["front_n"] = {"r": [0, 10, 14, -35, -15, 0][f]}
        b["front_f"] = {"r": [0, 8, 12, -30, -12, 0][f]}
        b["tail"] = {"r": [0, -10, -15, 10, 5, 0][f]}
    else:
        o = 1 if d == "down" else -1
        b["root"] = {"y": o * [0, -2, -3, 5, 3, 1][f]}
        b["head"] = {"y": o * [0, -0.5, -1, 2, 1, 0.3][f]}
        b["tail"] = {"r": [0, -8, -12, 10, 5, 0][f]}
    return {"bones": b}


def hurt(f, n, role):
    d = role["dir"]
    b = {"body": {"sy": [0.9, 0.97][f], "sx": [1.05, 1.02][f]}, "tail": {"r": [-14, -6][f]}}
    if d == "side":
        b["root"] = {"x": [-5, -2][f]}
        b["body"]["r"] = [-5, -2][f]
        b["head"] = {"r": [-12, -5][f]}
    else:
        o = 1 if d == "down" else -1
        b["root"] = {"y": -o * [4, 1.5][f]}
        b["head"] = {"y": -o * [1, 0.4][f]}
    return {"bones": b}


def die(f, n, role):
    d = role["dir"]
    if d == "side":
        # khuỵu xuống: chân xoè ngang, thân hạ thấp nén dẹt, đầu gục, đuôi duỗi
        k = [0, 0.25, 0.55, 0.85, 1, 1][f]
        b = {"body": {"sy": 1 - 0.28 * k, "sx": 1 + 0.04 * k},
             "head": {"r": 22 * k, "y": 3 * k},
             "tail": {"r": -25 * k},
             "hind_n": {"r": 60 * k, "y": 6 * k}, "hind_f": {"r": 55 * k, "y": 6 * k},
             "front_n": {"r": -60 * k, "y": 6 * k}, "front_f": {"r": -55 * k, "y": 6 * k}}
        return {"bones": b}
    # down / up: ngã nghiêng 90°, quay quanh tâm thân rồi hạ cho sát đất
    ang = [0, 12, 40, 75, 90, 90][f]
    hc = 30.0
    a = math.radians(ang)
    drop = [0, 0, 2, 7, 11, 11][f]
    b = {"root": {"r": ang, "x": -hc * math.sin(a), "y": -hc * (1 - math.cos(a)) + drop},
         "head": {"r": [0, 4, 10, 16, 18, 18][f]}, "tail": {"r": [0, 10, 20, 25, 25, 25][f]}}
    legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
    for lg in legs:
        b[lg] = {"r": -[0, 8, 20, 30, 35, 35][f]}
    return {"bones": b}


ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
