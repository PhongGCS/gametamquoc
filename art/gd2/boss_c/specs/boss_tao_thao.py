"""
Spec rig — boss_tao_thao (Tào Tháo tại Xích Bích, cấp 150; khớp npc_tao_thao; ô 256, cao ~200 px). Toạ độ theo ảnh gốc
đã tách nền art/gd2/boss_c/work/rgba/tt_<dir>_v1.png (896×1200). Dựa trên spec boss_vien_thieu (boss_b), hoạt ảnh giữ nguyên.
Kiếm = Ỷ Thiên: kiếm báu vt_sword_v1 tô chuôi đen (tools/recolor_sword.py).

Biến thể màu (vùng 7, 0 credit): đặt env TT_VARIANT=han_trung -> đọc ảnh nguồn work/rgba/tt_<dir>_han_trung.png
(sinh bằng tools/recolor_variant.py: áo choàng tím Ngụy, giáp tối) và CODE = boss_tao_thao_han_trung.

Góc (Godot, y xuống): dương = chiều kim đồng hồ. Góc "thế giới" của kiếm W: 0 = mũi kiếm hướng lên, 90 = sang phải,
180 = xuống. Kiếm là con của tay: r_kiếm = W - r_tay + TILT*o (down/up), W - r_tay - SIDE_TILT (side).
Vùng tô bù sau tay = tô phẳng màu áo choàng/giáp đen (inpaint lấy màu sáng -> loang nâu).
Hàng skill = PHÁT LỆNH: giơ kiếm hiệu lệnh, frame 5 chém kiếm chỉ ra trước (phát lệnh / tên bắn).
"""

import os
from pathlib import Path

B = Path(__file__).resolve().parents[1]          # art/gd2/boss_c/
RGBA = B / "work/rgba"
VAR = os.environ.get("TT_VARIANT", "")
SRCV = {"down": "v1", "up": "v1", "side": "v3"}   # ảnh gốc chọn (side v3: mũ quan + đầu chibi, vẽ lại cho vùng 7)
SFX = {d: (f"_{VAR}" if VAR else f"_{v}") for d, v in SRCV.items()}
SWORD = str(RGBA / "tt_sword_v1.png")
CODE = "boss_tao_thao" + (f"_{VAR}" if VAR else "")
SW_H, SW_GRIP = 0.42, 0.755
TILT = 150
SIDE_TILT = 110

DOWN = {
    "src": str(RGBA / f"tt_down{SFX['down']}.png"),
    "feet_x": 450,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (450, 1118)),
        "body": ("root", (450, 960)),
        "head": ("body", (450, 470)),
        "arm_l": ("body", (225, 625)),
        "arm_r": ("body", (680, 630)),
        "weapon": ("arm_l", (95, 785)),
        "leg_l": ("root", (305, 1030)),
        "leg_r": ("root", (595, 1035)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(270, 55), (620, 55), (620, 395), (585, 425), (530, 460), (440, 472), (428, 514), (382, 514),
                  (370, 470), (330, 452), (298, 427), (270, 397)]},
        {"name": "arm_l", "bone": "arm_l", "z": 5,
         "poly": [(38, 700), (100, 655), (130, 622), (170, 607), (250, 614), (292, 628), (282, 660), (228, 725),
                  (178, 790), (155, 852), (38, 852)]},
        {"name": "arm_r", "bone": "arm_r", "z": 5,
         "poly": [(612, 615), (680, 605), (722, 625), (792, 645), (835, 705), (862, 760), (862, 862), (735, 862),
                  (722, 795), (682, 725), (612, 665)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(225, 1028), (385, 1028), (385, 1102), (225, 1102)]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(530, 1030), (662, 1030), (662, 1130), (530, 1130)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(345, 430), (560, 430), (560, 520), (345, 520)], "inpaint": True},
                   {"poly": [(150, 620), (292, 620), (292, 805), (150, 805)], "sample": (190, 900)},
                   {"poly": [(612, 620), (745, 620), (745, 805), (612, 805)], "sample": (760, 900)},
                   {"poly": [(285, 995), (380, 995), (380, 1040), (285, 1040)], "inpaint": True},
                   {"poly": [(545, 1000), (640, 1000), (640, 1045), (545, 1045)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"), "pads": {}},
}

UP = {
    "src": str(RGBA / f"tt_up{SFX['up']}.png"),
    "feet_x": 450,
    "leg_squeeze": 0,
    "bones": {
        "root": (None, (450, 1120)),
        "body": ("root", (450, 960)),
        "head": ("body", (450, 430)),
        "arm_l": ("body", (215, 600)),
        "arm_r": ("body", (685, 600)),
        "weapon": ("arm_r", (800, 790)),
        "leg_l": ("root", (305, 1035)),
        "leg_r": ("root", (590, 1035)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(285, 55), (612, 55), (612, 400), (572, 428), (520, 440), (450, 446), (380, 440), (330, 428),
                  (285, 400)]},
        {"name": "arm_l", "bone": "arm_l", "z": 2,
         "poly": [(48, 742), (92, 690), (128, 600), (170, 560), (250, 570), (255, 640), (205, 720), (162, 772),
                  (152, 842), (48, 842)]},
        {"name": "arm_r", "bone": "arm_r", "z": 2,
         "poly": [(645, 570), (722, 555), (765, 600), (802, 690), (848, 758), (848, 842), (745, 842), (735, 772),
                  (695, 720), (645, 640)]},
        {"name": "leg_l", "bone": "leg_l", "z": 0,
         "poly": [(230, 1035), (378, 1035), (378, 1126), (230, 1126)]},
        {"name": "leg_r", "bone": "leg_r", "z": 0,
         "poly": [(515, 1035), (665, 1035), (665, 1128), (515, 1128)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(340, 415), (560, 415), (560, 475), (340, 475)], "inpaint": True},
                   {"poly": [(205, 590), (258, 590), (258, 770), (205, 770)], "sample": (300, 800)},
                   {"poly": [(642, 590), (695, 590), (695, 770), (642, 770)], "sample": (600, 800)}]},
        {"name": "weapon", "bone": "weapon", "z": 1, "image": SWORD, "height_frac": SW_H, "grip_frac": SW_GRIP,
         "bake_rot": -TILT, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"), "pads": {}},
}

SIDE = {
    "src": str(RGBA / f"tt_side{SFX['side']}.png"),
    "feet_x": 480,
    "leg_squeeze": 0.15,
    "bones": {
        "root": (None, (480, 1145)),
        "body": ("root", (470, 980)),
        "head": ("body", (470, 560)),
        "arm_f": ("body", (370, 735)),     # tay xa (sau thân)
        "arm_n": ("body", (360, 730)),     # tay gần, cầm kiếm
        "weapon": ("arm_n", (385, 910)),
        "leg_b": ("root", (365, 1060)),
        "leg_f": ("root", (580, 1060)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(230, 40), (690, 40), (690, 625), (590, 625), (560, 585), (500, 575), (430, 556), (370, 560),
                  (300, 546), (230, 530)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(295, 715), (410, 715), (405, 800), (405, 860), (437, 905), (432, 957), (338, 957), (313, 880),
                  (298, 800)]},
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(300, 1055), (470, 1055), (470, 1152), (300, 1152)]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(500, 1055), (658, 1055), (658, 1152), (500, 1152)]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(295, 715), (410, 715), (410, 960), (295, 960)], "sample": (460, 900)},
                   {"poly": [(350, 540), (600, 540), (600, 612), (350, 612)], "inpaint": True},
                   {"poly": [(320, 1040), (460, 1040), (460, 1070), (320, 1070)], "inpaint": True},
                   {"poly": [(520, 1040), (640, 1040), (640, 1070), (520, 1070)], "inpaint": True}]},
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
    return b          # không có đuôi khăn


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
    hold = [0, 60, 120, 125, 122, 50, 50, 10][f]
    W = [-TILT, -30, -18, -15, -18, -135, -135, -148][f]
    other = [0, 10, 20, 25, 25, 15, 15, 5][f]
    b = _hv(role, hold, other, W)
    # Tào Tháo dang tay rộng: f5-6 kiếm chỉ RA TRƯỚC (về phía người xem) = chéo xuống, rút ngắn phối cảnh (sy 0.7)
    b["weapon"]["sy"] = [1, 1, 1, 1, 1, 0.7, 0.7, 1][f]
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
