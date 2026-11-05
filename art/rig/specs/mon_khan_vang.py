"""
Spec rig — mon_khan_vang (Lính Khăn Vàng, quái người cấp 8). Ảnh gốc đã tách nền:
art/mon_human/work/rgba/khan_vang_<dir>_rig_v*.png (864×1184). Giáo tre: art/mon_human/work/rgba/bamboo_spear_v1.png.
Cao 96 px như hero (STYLE_GUIDE §3: 92–96). Hàng (MON_ROWS): idle 4 · walk 6 · attack 6 (đâm giáo, 12 fps,
frame 4 trúng đòn) · hurt 2 · die 6. idle / walk / hurt / die dùng chung art/rig/anims_common.py.

Quy ước góc (Godot, trục y hướng xuống): dương = quay chiều kim đồng hồ.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anims_common import _slide, die, hurt, idle, walk  # noqa: E402

A = Path(__file__).resolve().parents[2]          # art/
RGBA = A / "mon_human/work/rgba"
SPEAR = str(RGBA / "bamboo_spear_v1.png")
H = 94   # cao 94 px lúc nghỉ -> nhấp nhô idle vẫn trong 92–96 (STYLE_GUIDE §3)
CODE = "mon_khan_vang"
SP_H, SP_GRIP = 0.88, 0.70
DOWN_TILT = -12   # xuống / lên: giáo nghiêng nhẹ ra ngoài để mũi giáo không bị đầu che
SIDE_TILT = -35   # ngang: giáo ngả ra sau vai như vác, không trùng cánh tay

DOWN = {
    "src": str(RGBA / "khan_vang_down_rig_v1.png"),
    "feet_x": 440, "height_px": H,
    "bones": {
        "root": (None, (440, 1116)),
        "body": ("root", (440, 880)),
        "head": ("body", (430, 548)),
        "arm_l": ("body", (318, 598)),
        "arm_r": ("body", (548, 598)),
        "weapon": ("arm_l", (238, 835)),
        "leg_l": ("root", (340, 880)),
        "leg_r": ("root", (525, 880)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(120, 30), (780, 30), (780, 565), (560, 565), (545, 550), (480, 542), (420, 550), (370, 542),
                  (320, 546), (120, 546)]},
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(180, 640), (270, 560), (318, 570), (320, 620), (310, 660), (302, 700), (292, 760), (280, 800),
                  (285, 880), (180, 880)],
         "fills": [{"poly": [(290, 560), (335, 560), (335, 700), (300, 700)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(545, 560), (600, 560), (690, 760), (690, 910), (580, 910), (585, 820), (575, 760), (565, 710),
                  (558, 650), (548, 600)],
         "fills": [{"poly": [(530, 560), (570, 560), (570, 700), (548, 700)], "inpaint": True}]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(265, 905), (412, 905), (412, 1090), (265, 1090)],
         "fills": [{"poly": [(285, 860), (405, 860), (405, 910), (285, 910)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(445, 905), (610, 905), (610, 1125), (445, 1125)],
         "fills": [{"poly": [(455, 860), (590, 860), (590, 910), (455, 910)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(330, 520), (550, 520), (550, 590), (330, 590)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": SPEAR, "height_frac": SP_H, "grip_frac": SP_GRIP,
         "bake_rot": DOWN_TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r")},
}

UP = {
    "src": str(RGBA / "khan_vang_up_rig_v1.png"),
    "feet_x": 430, "height_px": H,
    "bones": {
        "root": (None, (430, 1115)),
        "body": ("root", (430, 880)),
        "head": ("body", (430, 555)),
        "arm_l": ("body", (305, 600)),
        "arm_r": ("body", (548, 600)),
        "weapon": ("arm_r", (640, 850)),
        "leg_l": ("root", (335, 880)),
        "leg_r": ("root", (515, 880)),
    },
    "parts": [
        # tay khai báo trước đầu: phần đuôi khăn chạm vai vẫn thuộc đầu nhờ đa giác đầu bám mép đuôi khăn
        {"name": "arm_l", "bone": "arm_l", "z": 3,
         "poly": [(190, 640), (265, 602), (300, 600), (318, 620), (310, 680), (298, 740), (285, 800), (280, 880),
                  (190, 880)],
         "fills": [{"poly": [(285, 570), (325, 570), (325, 700), (300, 700)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 3,
         "poly": [(530, 585), (560, 580), (690, 780), (690, 900), (600, 900), (600, 810), (575, 740), (560, 680),
                  (548, 620)],
         "fills": [{"poly": [(530, 570), (568, 570), (568, 700), (548, 700)], "inpaint": True}]},
        {"name": "head", "bone": "head", "z": 7,
         "poly": [(120, 30), (780, 30), (780, 560), (540, 560), (470, 552), (452, 560), (425, 620), (370, 622),
                  (352, 560), (312, 560), (305, 608), (120, 608)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(255, 898), (410, 898), (410, 1095), (255, 1095)],
         "fills": [{"poly": [(275, 860), (400, 860), (400, 902), (275, 902)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(440, 900), (605, 900), (605, 1120), (440, 1120)],
         "fills": [{"poly": [(450, 860), (590, 860), (590, 905), (450, 905)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [{"poly": [(320, 530), (545, 530), (545, 600), (320, 600)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 2, "image": SPEAR, "height_frac": SP_H, "grip_frac": SP_GRIP,
         "flip": True, "bake_rot": DOWN_TILT},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l")},
}

SIDE = {
    "src": str(RGBA / "khan_vang_side_rig_v2.png"),
    "feet_x": 430, "height_px": H,
    "bones": {
        "root": (None, (430, 1127)),
        "body": ("root", (430, 960)),
        "head": ("body", (440, 560)),
        "arm_f": ("body", (375, 612)),     # tay xa (sau thân)
        "arm_n": ("body", (385, 612)),     # tay gần (trước thân), cầm giáo
        "weapon": ("arm_n", (395, 885)),
        "leg_b": ("root", (375, 960)),     # chân gần (thấp hơn, vẽ trước)
        "leg_f": ("root", (450, 955)),     # chân xa
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(100, 30), (720, 30), (720, 575), (540, 575), (470, 560), (420, 548), (380, 535), (340, 520),
                  (260, 600), (100, 600)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(328, 575), (432, 575), (432, 640), (415, 670), (380, 705), (372, 740), (380, 790), (405, 830),
                  (430, 860), (432, 930), (355, 930), (345, 880), (338, 820), (330, 780), (326, 700), (326, 620)]},
        {"name": "leg_b", "bone": "leg_b", "z": 2,
         "poly": [(325, 995), (408, 995), (408, 1062), (465, 1062), (465, 1135), (325, 1135)],
         "fills": [{"poly": [(335, 950), (408, 950), (408, 1000), (335, 1000)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 1,
         "poly": [(408, 985), (530, 985), (530, 1062), (408, 1062)],
         "fills": [{"poly": [(410, 940), (500, 940), (500, 990), (410, 990)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(320, 570), (440, 570), (440, 935), (320, 935)], "inpaint": True},
                   {"poly": [(340, 510), (560, 510), (560, 590), (340, 590)], "inpaint": True}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 7, "image": SPEAR, "height_frac": SP_H, "grip_frac": SP_GRIP,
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
    # Đâm giáo: 0 thủ thế · 1-2 kéo giáo về sau (anticipation) · 3 đâm · 4 TRÚNG (duỗi mạnh nhất) · 5 thu về
    if role["dir"] == "side":
        arm = [0, 30, 45, -25, -40, -15][f]           # dương = ra sau
        world = [SIDE_TILT, 70, 80, 90, 90, 60][f]   # 90 = mũi giáo chĩa thẳng tới trước
        slide = [0, 0, 0, 14, 22, 8][f]             # lùi giáo trong tay để mũi không ra khỏi ô
        loc = _n(world - arm - SIDE_TILT)
        b = {"body": {"r": [0, -5, -7, 4, 8, 2][f], "x": [0, -1.5, -2.5, 1, 2.5, 0.5][f],
                      "sy": [1, 0.98, 0.96, 1.01, 1.03, 1][f]},
             "head": {"r": [0, -2, -3, 2, 3, 1][f]},
             "arm_n": {"r": arm}, "weapon": {"r": loc, **_slide(slide, loc)},
             "arm_f": {"r": [0, 20, 30, -35, -60, -15][f]},
             role["legs"][0]: {"r": [0, 6, 9, -14, -22, -8][f]},
             role["legs"][1]: {"r": [0, -5, -7, 12, 18, 6][f]}}
        z = {"weapon": [7, 7, 7, 9, 9, 9][f], "arm_n": [6, 6, 6, 10, 10, 10][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    if role["dir"] == "down":
        # đâm về phía camera: giáo chúi xuống trước thân, rút ngắn (phối cảnh)
        arm = [0, 25, 35, -20, -50, -20][f]
        world = [DOWN_TILT, -15, -25, 120, 125, 80][f]
        fs = [1, 1, 1, 0.8, 0.75, 1][f]
        slide = [0, 6, 10, 12, -2, 6][f]
        z = {"weapon": [2, 2, 2, 8, 8, 8][f], role["hold"]: [3, 3, 3, 9, 9, 9][f]}
    else:
        # quay lưng: đâm ra xa camera -> giáo vọt lên phía trên màn hình, khuất sau đầu / thân
        arm = [0, 15, 25, -15, -30, -10][f]
        world = [DOWN_TILT, 10, 15, -30, -38, -20][f]
        fs = [1, 1, 1, 0.9, 0.85, 0.95][f]
        slide = [0, 0, 0, -8, -14, -4][f]
        z = {"weapon": [2, 2, 2, 2, 2, 2][f]}
    loc = _n(world - arm - DOWN_TILT)
    b = {"body": {"r": [0, -3, -5, 3, 6, 2][f] * o, "sy": [1, 1.01, 1.02, 0.98, 0.95, 1][f],
                  "y": [0, -0.5, -1, 0, 1, 0][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": loc * o, "sy": fs, **_slide(slide, loc * o)},
         role["other"]: {"r": [0, 8, 12, -5, -12, 0][f] * -o},
         "head": {"r": [0, -2, -3, 2, 4, 1][f] * o}}
    return {"bones": b, "z": z}


def die_(f, n, role):
    fr = die(f, n, role)
    if role["dir"] == "side":
        # tay gần duỗi dọc thân khi nằm (không chĩa xuống đất) -> giáo nằm trên người, không tràn đáy ô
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
