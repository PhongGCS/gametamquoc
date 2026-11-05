"""
Spec rig — hero_cung_nam (Thần Xạ nam, cung gỗ, ống tên sau lưng). Toạ độ theo ảnh gốc đã tách nền
(art/buoc2/work/rgba/cung_nam_<dir>_rig_v*.png, 896×1200). Animation chung: art/rig/anims_common.py.
Ảnh hướng ngang gốc quay mặt sang TRÁI nên dùng mirror=True (toạ độ vẫn ghi theo ảnh gốc).
Cung cầm tay trái nhân vật; tay phải kéo dây. Mũi tên bay là VFX riêng (fx_arrow), không vẽ ở đây.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anims_common import anim_list  # noqa: E402

A = Path(__file__).resolve().parents[2]
RGBA = A / "buoc2/work/rgba"
BOW = str(RGBA / "bow_v1.png")
PICK = str(RGBA / "pickaxe_v1.png")
CODE = "hero_cung_nam"
BOW_H, BOW_GRIP = 0.55, 0.62


def _legs(lp, rp, fills_y=(895, 935), x0=350, x1=700):
    y0, y1 = fills_y
    return [
        {"name": lp[0], "bone": lp[0], "z": 1, "poly": [(x0, 938), (522, 938), (522, 1130), (x0, 1130)],
         "fills": [{"poly": [(400, y0), (500, y0), (500, y1 + 5), (400, y1 + 5)], "sample": (450, 958)}]},
        {"name": rp[0], "bone": rp[0], "z": 1, "poly": [(524, 938), (x1, 938), (x1, 1135), (524, 1135)],
         "fills": [{"poly": [(545, y0), (640, y0), (640, y1 + 5), (545, y1 + 5)], "sample": (600, 958)}]},
    ]


DOWN = {
    "src": str(RGBA / "cung_nam_down_rig_v1.png"),
    "feet_x": 520,
    "bones": {
        "root": (None, (520, 1127)),
        "body": ("root", (520, 905)),
        "head": ("body", (520, 556)),
        "arm_l": ("body", (350, 662)),
        "arm_r": ("body", (690, 665)),
        "weapon": ("arm_r", (725, 870)),
        "tool": ("arm_r", (725, 870)),
        "leg_l": ("root", (450, 905)),
        "leg_r": ("root", (600, 905)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(300, 40), (760, 40), (760, 410), (735, 470), (700, 525), (620, 558), (380, 558),
                  (310, 520)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(300, 640), (385, 650), (395, 720), (382, 792), (374, 925), (268, 925), (268, 720)],
         "fills": [{"poly": [(320, 600), (400, 610), (395, 722), (310, 700)], "sample": (330, 722)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(660, 650), (745, 640), (782, 720), (782, 940), (675, 940), (668, 860), (655, 780)],
         "fills": [{"poly": [(650, 600), (740, 600), (745, 700), (660, 700)], "sample": (720, 702)}]},
        *_legs(("leg_l",), ("leg_r",)),
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(440, 520), (600, 520), (600, 585), (440, 585)], "sample": (520, 590)}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": BOW, "height_frac": BOW_H, "grip_frac": BOW_GRIP},
        {"name": "tool", "bone": "tool", "z": 8, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False, "flip": True},
    ],
    "role": {"dir": "down", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

UP = {
    "src": str(RGBA / "cung_nam_up_rig_v2.png"),
    "feet_x": 522,
    "bones": {
        "root": (None, (522, 1117)),
        "body": ("root", (522, 900)),
        "head": ("body", (515, 551)),
        "arm_l": ("body", (345, 665)),
        "arm_r": ("body", (695, 665)),
        "weapon": ("arm_l", (313, 875)),
        "tool": ("arm_l", (313, 875)),
        "leg_l": ("root", (450, 900)),
        "leg_r": ("root", (595, 900)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7, "poly": [(300, 40), (740, 40), (740, 551), (300, 551)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(270, 650), (380, 660), (392, 740), (385, 800), (378, 935), (262, 935), (262, 700)],
         "fills": [{"poly": [(300, 610), (390, 610), (392, 700), (300, 700)], "sample": (330, 722)}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(660, 660), (770, 650), (782, 700), (782, 935), (668, 935), (660, 830), (650, 740)],
         "fills": [{"poly": [(655, 610), (745, 610), (745, 700), (655, 700)], "sample": (710, 722)}]},
        *_legs(("leg_l",), ("leg_r",)),
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(440, 520), (600, 520), (600, 580), (440, 580)], "sample": (520, 600)}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": BOW, "height_frac": BOW_H, "grip_frac": BOW_GRIP,
         "flip": True},
        {"name": "tool", "bone": "tool", "z": 8, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "up", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

SIDE = {
    "src": str(RGBA / "cung_nam_side_rig_v1.png"),
    "mirror": True,
    "feet_x": 510,
    "bones": {
        "root": (None, (510, 1111)),
        "body": ("root", (510, 900)),
        "head": ("body", (505, 552)),
        "arm_n": ("body", (350, 665)),     # tay trái gốc -> sau khi lật là tay phía trước (cầm cung)
        "arm_f": ("body", (690, 665)),
        "weapon": ("arm_n", (318, 875)),
        "tool": ("arm_n", (318, 875)),
        "leg_f": ("root", (450, 900)),
        "leg_b": ("root", (595, 900)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(280, 40), (760, 40), (760, 430), (740, 470), (700, 540), (600, 560), (400, 556),
                  (280, 520)]},
        {"name": "arm_n", "bone": "arm_n", "z": 4,
         "poly": [(275, 650), (395, 660), (405, 740), (395, 800), (390, 935), (268, 935), (268, 700)],
         "fills": [{"poly": [(310, 610), (400, 610), (405, 700), (310, 700)], "sample": (335, 722)}]},
        {"name": "arm_f", "bone": "arm_f", "z": 2,
         "poly": [(650, 650), (745, 640), (782, 720), (782, 940), (675, 940), (665, 860), (650, 780)],
         "fills": [{"poly": [(640, 600), (735, 600), (745, 700), (650, 700)], "sample": (715, 722)}]},
        *_legs(("leg_f",), ("leg_b",), x0=280, x1=730),
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(420, 520), (590, 520), (590, 585), (420, 585)], "sample": (505, 600)}]},
        {"name": "weapon", "bone": "weapon", "z": 5, "image": BOW, "height_frac": BOW_H, "grip_frac": BOW_GRIP},
        {"name": "tool", "bone": "tool", "z": 9, "image": PICK, "height_frac": 0.42, "grip_frac": 0.85,
         "visible": False},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "die_lift": 32, "gather_dip": 45, "gather_lift3": -40},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}

# Màu cho cặp chân ngồi khi cưỡi (hình dáng dùng chung: rig_build.RIDE_LEG_SHAPES)
RIDE_COLORS = {"pants": "#7A5230", "boot": "#A0703A"}   # quần nâu đất, ủng da sáng


def attack(f, n, role):
    # Bắn Tên: nâng cung (1) → kéo dây (2-3, căng nhất ở 3) → THẢ (4: tay kéo bật ra sau, giật nhẹ) → thu (5)
    if role["dir"] == "side":
        arm = [0, -60, -88, -90, -88, -50][f]           # tay cầm cung duỗi thẳng về phía trước
        draw = [0, -80, -55, -35, 15, -20][f]           # tay kéo dây: -80 chạm dây → kéo về sau → bật ra
        b = {"arm_n": {"r": arm}, "weapon": {"r": -arm},  # cung luôn dựng đứng
             "arm_f": {"r": draw},
             "body": {"r": [0, -2, -3, -3, 2, 0][f], "x": [0, 0, -1, -1, -2, 0][f]},
             "head": {"r": [0, -2, -2, -2, 0, 0][f]}}
        return {"bones": b, "z": {"weapon": [5, 9, 9, 9, 9, 9][f], "arm_n": [4, 10, 10, 10, 10, 10][f],
                                  "arm_f": [2, 6, 6, 6, 6, 2][f]}}
    o = role["out"]
    arm = [0, -30, -50, -55, -50, -20][f]               # đưa cung ra trước ngực
    draw = [0, -35, -55, -60, 15, -10][f]
    b = {role["hold"]: {"r": arm * o}, "weapon": {"r": -arm * o},
         role["other"]: {"r": -draw * o},
         "body": {"y": [0, 0, 0.5, 0.5, 1.5, 0][f], "sy": [1, 1, 0.98, 0.97, 1.02, 1][f]},
         "head": {"r": [0, 0, -1, -1, 1, 0][f] * o}}
    z = {"weapon": [4, 8, 8, 8, 8, 8][f], role["hold"]: [3, 9, 9, 9, 9, 9][f],
         role["other"]: [3, 9, 9, 9, 9, 3][f]} if role["dir"] == "down" else {}
    return {"bones": b, "z": z}


def cast(f, n, role):
    # Ưng Nhãn / Tiễn Vũ: giơ cung chĩa lên trời, thân vươn
    if role["dir"] == "side":
        arm = [0, -80, -130, -140, -130, -60][f]
        b = {"arm_n": {"r": arm}, "weapon": {"r": [0, 40, 95, 105, 95, 30][f]},
             "arm_f": {"r": [0, -70, -110, -115, -110, -40][f]},
             "body": {"y": [0, -1, -2, -3, -2, -1][f], "sy": [1, 1.02, 1.04, 1.05, 1.04, 1.01][f]},
             "head": {"r": [0, -4, -8, -9, -8, -3][f]}}
        return {"bones": b, "z": {"weapon": [5, 9, 9, 9, 9, 5][f], "arm_n": [4, 10, 10, 10, 10, 4][f]}}
    o = role["out"]
    arm = [0, 60, 100, 110, 100, 45][f]
    b = {role["hold"]: {"r": arm * o}, "weapon": {"r": -[0, 50, 85, 95, 85, 40][f] * o},
         role["other"]: {"r": -[0, 40, 80, 90, 80, 30][f] * o},
         "body": {"y": [0, -1, -2, -3, -2, -1][f], "sy": [1, 1.02, 1.04, 1.05, 1.04, 1.01][f]},
         "head": {"y": [0, -0.5, -1, -1, -1, 0][f]}}
    return {"bones": b}


ANIM_LIST = anim_list(attack, cast)
ANIMS = {d: ANIM_LIST for d in DIRS}
