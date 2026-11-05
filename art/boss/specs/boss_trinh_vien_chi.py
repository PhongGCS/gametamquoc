"""
Spec rig — boss_trinh_vien_chi (Trình Viễn Chí, ô 256). Toạ độ đa giác / điểm xoay theo ảnh gốc đã tách nền
(art/boss/work/rgba/boss_<dir>_*.png, 896×1200). Giá trị animation: px ở 1x (ô 256, boss cao 200 px) và độ.

Quy ước góc (Godot, trục y hướng xuống): dương = quay chiều kim đồng hồ.
Tay buông thẳng: quay dương -> bàn tay lệch sang TRÁI màn hình. Góc "thế giới" của chùy W: 0 = đầu chùy hướng lên,
90 = sang phải, 180 = xuống. Chùy là con của tay: r_chùy = W - r_tay - nghiêng sẵn.
Hướng down/up: góc ghi cho tay cầm bên trái màn hình (o = +1), nhân o để lật cho hướng up.
"""

from pathlib import Path

B = Path(__file__).resolve().parents[1]          # art/boss/
RGBA = B / "work/rgba"
MACE = str(RGBA / "mace_v1.png")
CODE = "boss_trinh_vien_chi"
MACE_H, MACE_GRIP = 0.46, 0.84                   # chùy dài 0.46 chiều cao boss, cầm ở quấn da
TILT = 12                                         # down/up: đầu chùy ngả ra ngoài 12° lúc nghỉ
SIDE_TILT = 60                                    # ngang: đầu chùy chĩa ra trước-lên 60° (thế thủ)

DOWN = {
    "src": str(RGBA / "boss_down_v2.png"),
    "feet_x": 450,
    "bones": {
        "root": (None, (450, 1115)),
        "body": ("root", (450, 950)),
        "head": ("body", (430, 465)),
        "pad_l": ("body", (215, 470)),
        "pad_r": ("body", (640, 470)),
        "arm_l": ("body", (190, 520)),
        "arm_r": ("body", (690, 540)),
        "weapon": ("arm_l", (112, 785)),
        "leg_l": ("root", (300, 975)),
        "leg_r": ("root", (585, 985)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(250, 60), (740, 60), (740, 330), (600, 330), (575, 365), (560, 420), (530, 470), (470, 495),
                  (380, 495), (320, 460), (295, 400), (265, 330)]},
        {"name": "arm_l", "bone": "arm_l", "z": 5,
         "poly": [(30, 600), (205, 600), (222, 640), (212, 700), (196, 745), (175, 760), (172, 842), (30, 842)],
         "fills": [{"poly": [(150, 448), (225, 448), (235, 520), (232, 600), (150, 605), (118, 560), (115, 480)],
                    "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 5,
         "poly": [(655, 620), (815, 590), (848, 640), (848, 775), (810, 790), (810, 893), (652, 893), (652, 800), (648, 700)],
         "fills": [{"poly": [(650, 470), (740, 465), (770, 520), (765, 600), (690, 625), (655, 600), (640, 520)],
                    "inpaint": True}]},
        {"name": "pad_l", "bone": "pad_l", "z": 6,
         "poly": [(85, 540), (110, 440), (170, 390), (240, 335), (300, 330), (305, 420), (275, 500), (240, 560),
                  (215, 600), (90, 600)]},
        {"name": "pad_r", "bone": "pad_r", "z": 6,
         "poly": [(545, 320), (650, 310), (770, 370), (815, 450), (840, 550), (815, 590), (700, 620),
                  (640, 600), (600, 550), (560, 500), (535, 420)]},
        {"name": "leg_l", "bone": "leg_l", "z": 1,
         "poly": [(195, 990), (375, 990), (375, 1090), (195, 1090)],
         "fills": [{"poly": [(240, 930), (360, 930), (360, 995), (240, 995)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 1,
         "poly": [(505, 1000), (660, 1000), (660, 1125), (505, 1125)],
         "fills": [{"poly": [(520, 930), (640, 930), (640, 1005), (520, 1005)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(330, 400), (560, 400), (560, 520), (330, 520)], "inpaint": True},
                   # áo choàng sau 2 tay: lộ ra khi tay vung đi
                   {"poly": [(130, 500), (215, 500), (205, 600), (196, 745), (172, 845), (95, 845), (98, 700)],
                    "inpaint": True, "src_poly": [(85, 846), (180, 846), (180, 1005), (85, 1005)]},
                   {"poly": [(650, 500), (760, 500), (845, 640), (845, 893), (690, 893), (660, 700)],
                    "inpaint": True, "src_poly": [(812, 600), (860, 600), (860, 1035), (690, 1035), (690, 896),
                                                  (812, 896)]}]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": MACE, "height_frac": MACE_H, "grip_frac": MACE_GRIP,
         "bake_rot": -TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("leg_l", "leg_r"),
             "pads": {"arm_l": "pad_l", "arm_r": "pad_r"}},
}

UP = {
    "src": str(RGBA / "boss_up_v1.png"),
    "feet_x": 455,
    "bones": {
        "root": (None, (455, 1100)),
        "body": ("root", (455, 960)),
        "head": ("body", (450, 380)),
        "pad_l": ("body", (225, 450)),
        "pad_r": ("body", (650, 460)),
        "arm_l": ("body", (195, 510)),
        "arm_r": ("body", (690, 540)),
        "weapon": ("arm_r", (765, 815)),
        "leg_l": ("root", (300, 1000)),
        "leg_r": ("root", (600, 1000)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(285, 60), (615, 60), (615, 330), (560, 345), (520, 370), (475, 428), (435, 432), (320, 392),
                  (285, 330)]},
        {"name": "arm_l", "bone": "arm_l", "z": 2,
         "poly": [(60, 575), (190, 545), (213, 520), (200, 600), (185, 700), (170, 800), (158, 860), (60, 860)],
         "fills": [{"poly": [(120, 460), (240, 460), (225, 580), (110, 590)], "inpaint": True}]},
        {"name": "arm_r", "bone": "arm_r", "z": 2,
         "poly": [(630, 590), (800, 545), (845, 600), (845, 880), (700, 880), (698, 780), (685, 720), (648, 640)],
         "fills": [{"poly": [(620, 470), (780, 470), (800, 560), (640, 600)], "inpaint": True}]},
        {"name": "pad_l", "bone": "pad_l", "z": 6,
         "poly": [(95, 545), (120, 450), (180, 360), (250, 320), (310, 325), (300, 420), (250, 470), (225, 520),
                  (190, 550), (100, 580)]},
        {"name": "pad_r", "bone": "pad_r", "z": 6,
         "poly": [(560, 340), (650, 310), (740, 360), (780, 450), (810, 545), (790, 570), (700, 600), (650, 590),
                  (600, 540), (560, 490), (545, 420)]},
        {"name": "leg_l", "bone": "leg_l", "z": 0,
         "poly": [(225, 1020), (365, 1020), (365, 1095), (225, 1095)],
         "fills": [{"poly": [(255, 985), (350, 985), (350, 1025), (255, 1025)], "inpaint": True}]},
        {"name": "leg_r", "bone": "leg_r", "z": 0,
         "poly": [(510, 1020), (700, 1020), (700, 1110), (510, 1110)],
         "fills": [{"poly": [(530, 985), (650, 985), (650, 1025), (530, 1025)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(340, 330), (560, 330), (560, 430), (340, 430)], "inpaint": True}]},
        {"name": "weapon", "bone": "weapon", "z": 1, "image": MACE, "height_frac": MACE_H, "grip_frac": MACE_GRIP,
         "bake_rot": -TILT, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("leg_r", "leg_l"),
             "pads": {"arm_l": "pad_l", "arm_r": "pad_r"}},
}

SIDE = {
    "src": str(RGBA / "boss_side_v3.png"),
    "feet_x": 460,
    "bones": {
        "root": (None, (460, 1110)),
        "body": ("root", (455, 950)),
        "head": ("body", (480, 400)),
        "arm_f": ("body", (380, 490)),     # tay xa (sau thân)
        "arm_n": ("body", (355, 485)),     # tay gần, cầm chùy — xoay quanh tâm giáp vai
        "weapon": ("arm_n", (410, 862)),
        "leg_b": ("root", (345, 960)),     # chân sau
        "leg_f": ("root", (560, 975)),     # chân trước
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(150, 60), (640, 60), (640, 450), (560, 450), (505, 425), (465, 400), (450, 360), (330, 345),
                  (240, 350), (150, 360)]},
        {"name": "pad", "bone": "arm_n", "z": 7,
         "poly": [(205, 520), (225, 420), (280, 365), (360, 345), (440, 360), (500, 420), (510, 500), (470, 560),
                  (430, 610), (300, 625), (210, 610)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(225, 612), (300, 625), (430, 610), (445, 700), (440, 790), (495, 830), (495, 930), (320, 930),
                  (300, 860), (262, 800), (240, 700)],
         },
        {"name": "leg_b", "bone": "leg_b", "z": 1,
         "poly": [(250, 985), (440, 985), (440, 1110), (250, 1110)],
         "fills": [{"poly": [(300, 920), (420, 920), (420, 990), (300, 990)], "inpaint": True}]},
        {"name": "leg_f", "bone": "leg_f", "z": 2,
         "poly": [(475, 990), (670, 990), (670, 1120), (475, 1120)],
         "fills": [{"poly": [(495, 920), (610, 920), (610, 995), (495, 995)], "inpaint": True}]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(215, 600), (505, 600), (505, 940), (215, 940)], "sample": (540, 820)},
                   {"poly": [(330, 330), (520, 330), (520, 470), (330, 470)], "inpaint": True},
                   # vai dưới giáp: lộ ra khi giáp + tay xoay
                   {"poly": [(215, 400), (512, 400), (512, 615), (215, 615)], "sample": (540, 820)}]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": MACE, "height_frac": MACE_H, "grip_frac": MACE_GRIP,
         "bake_rot": SIDE_TILT},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
             "pads": {}, "tilt": SIDE_TILT},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


# ------------------------------------------------------------------ animation
# Mỗi hàm: (frame, số frame, role) -> {"bones": {bone: {r,x,y,sx,sy}}, "z": {...}}

def _pads(out, role, k=0.28):
    """Giáp vai xoay theo một phần góc tay (giáp nhấc nhẹ khi giơ tay)."""
    for arm, pad in role["pads"].items():
        r = out["bones"].get(arm, {}).get("r", 0.0)
        out["bones"][pad] = {"r": max(-40.0, min(40.0, k * r))}
    return out


def _wpn(role, W, A):
    """r chùy (cục bộ) để đầu chùy chỉ hướng thế giới W khi tay quay A (cả hai đã nhân o)."""
    if role["dir"] == "side":
        return W - A - SIDE_TILT
    return W - A + TILT * role["out"]


def _hv(role, hold, other, W, extra=None):
    """Down/up: hold/other = góc 'ra ngoài' (dương = vung ra xa thân), W = góc chùy cho tay trái màn hình."""
    o = role["out"]
    A = hold * o
    b = {role["hold"]: {"r": A}, role["other"]: {"r": -other * o}, "weapon": {"r": _wpn(role, W * o, A)}}
    return b


def idle(f, n, role):
    bob = [0, -1.5, -3, -1.5][f]
    sw = [0, 1, 2, 1][f]
    if role["dir"] == "side":
        b = {"body": {"y": bob}, "head": {"y": [0, 0, -0.5, 0][f]},
             "arm_n": {"r": sw}, "arm_f": {"r": -sw}}
    else:
        b = {"body": {"y": bob, "sx": [1, 1.005, 1.01, 1.005][f]}, "head": {"y": [0, 0, -0.5, 0][f]}}
        o = role["out"]
        b[role["hold"]] = {"r": sw * o}
        b[role["other"]] = {"r": -sw * o}
    return _pads({"bones": b}, role)


def walk(f, n, role):
    import math
    ph = 2 * math.pi * f / n
    s = math.sin(ph)
    if role["dir"] == "side":
        b = {"root": {"y": -3 * abs(s)},                  # bù mũi giày chúi xuống khi chân xoay
             "body": {"y": -5 * abs(s), "r": 1.5 * s}, "head": {"y": 0.6 * s},
             "leg_f": {"r": -18 * s}, "leg_b": {"r": 18 * s},
             "arm_n": {"r": 12 * s}, "arm_f": {"r": -12 * s}}
        b["weapon"] = {"r": -0.5 * b["arm_n"]["r"]}
        return _pads({"bones": b}, role)
    # bước nặng: chân nhấc luân phiên 10 px, thân nhún 5 px, lắc vai
    fl, fr = max(0.0, s), max(0.0, -s)
    b = {"body": {"y": -5 * abs(s), "r": 1.5 * s}, "head": {"y": 0.5 * s},
         "leg_l": {"y": -10 * fl, "sy": 1 - 0.12 * fl}, "leg_r": {"y": -10 * fr, "sy": 1 - 0.12 * fr},
         "arm_l": {"r": 8 * fr - 4 * fl, "y": 1.5 * fr - 2 * fl},
         "arm_r": {"r": -(8 * fl - 4 * fr), "y": 1.5 * fl - 2 * fr}}
    b["weapon"] = {"r": -0.6 * b[role["hold"]]["r"]}
    return _pads({"bones": b}, role)


def attack(f, n, role):
    # 0 thủ thế · 1-2 vung chùy lên cao sau đầu (anticipation) · 3 bổ xuống · 4 TRÚNG ĐÒN (vươn xa nhất) · 5 thu về
    if role["dir"] == "side":
        A = [0, 60, 130, -10, -45, -20][f]                 # dương = tay ra sau / lên
        W = [SIDE_TILT, 15, 14, 80, 125, 75][f]           # 90 = đầu chùy chĩa ra trước
        b = {"body": {"r": [0, -5, -8, 3, 5, 2][f], "x": [0, -2, -4, 1, 2, 0][f],
                      "sy": [1, 0.97, 0.95, 1.02, 1.03, 1][f]},
             "head": {"r": [0, -3, -5, 2, 5, 1][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 15, 25, -15, -30, -10][f]},
             "leg_f": {"r": [0, 5, 8, -10, -16, -6][f]}, "leg_b": {"r": [0, -4, -6, 8, 14, 5][f]}}
        return _pads({"bones": b, "z": {"weapon": [4, 4, 4, 9, 9, 9][f]}}, role)
    # down/up: bổ thẳng về phía trước (về phía camera) — chùy chĩa xuống được rút ngắn (phối cảnh)
    hold = [0, 25, 160, 60, 20, 12][f]
    W = [-TILT, 10, -5, 120, 195, 150][f]
    b = _hv(role, hold, [0, 15, 30, 10, -10, 0][f], W)
    b[role["hold"]]["sy"] = [1, 1, 0.95, 0.95, 0.9, 0.95][f]
    b["weapon"]["sy"] = [1, 0.95, 0.75, 0.9, 0.82, 0.9][f]
    o = role["out"]
    b["body"] = {"r": [0, -3, -5, 3, 4, 1][f] * o, "sy": [1, 0.97, 1.04, 0.98, 0.94, 0.98][f],
                 "sx": [1, 1, 0.98, 1.01, 1.04, 1.01][f], "y": [0, 1, -2, 1, 3, 1][f]}
    b["head"] = {"r": [0, -2, -3, 2, 3, 1][f] * o, "y": [0, 0, -1, 1, 2, 0][f]}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 9, 9, 9][f], role["hold"]: [5, 5, 5, 10, 10, 10][f]}
    return _pads({"bones": b, "z": z}, role)


def hurt(f, n, role):
    if role["dir"] == "side":
        b = {"body": {"r": [-8, -4][f], "x": [-4, -2][f], "sy": [0.94, 0.98][f]},
             "head": {"r": [-8, -3][f]}, "arm_n": {"r": [20, 10][f]}, "arm_f": {"r": [15, 8][f]}}
        return _pads({"bones": b}, role)
    o = role["out"]
    b = {"body": {"y": [-3, -1][f], "sx": [1.05, 1.02][f], "sy": [0.93, 0.97][f]},
         "head": {"r": [5 * o, 2 * o][f], "y": [-2, 0][f]}}
    b[role["hold"]] = {"r": [18, 8][f] * o}
    b[role["other"]] = {"r": -[18, 8][f] * o}
    return _pads({"bones": b}, role)


def die(f, n, role):
    # loạng choạng → khuỵu → đổ nghiêng → nằm (giữ frame cuối). Chùy rơi khỏi tay, nằm ngang.
    if role["dir"] == "side":
        lift = role.get("die_lift", 96)
        r = [0, -6, -22, -50, -86, -90][f]
        x = [0, 4, 24, 60, 98, 98][f]
        arm = [0, 20, 40, 60, 70, 70][f]
        b = {"root": {"r": r, "x": x, "y": [0, 0, -lift / 5, -lift / 1.6, -lift, -lift][f],
                      "sy": [1, 0.97, 1, 1, 0.96, 1][f]},
             "arm_n": {"r": arm}, "arm_f": {"r": [0, 15, 30, 45, 55, 55][f]},
             "leg_f": {"r": [0, -10, -20, -25, -20, -20][f]},
             "weapon": {"r": [0, 0.3, 0.6, 0.9, 1, 1][f] * (-arm - SIDE_TILT)}}
        return _pads({"bones": b}, role)
    lift = role.get("die_lift", 72)
    o = role["out"]
    r = [0, -5, 18, 50, 86, 90][f] * o
    x = [0, 2, -24, -60, -98, -98][f] * o
    b = {"root": {"r": r, "x": x, "y": [0, 0, -lift / 5, -lift / 1.6, -lift, -lift][f],
                  "sy": [1, 0.97, 1, 1, 0.96, 1][f]}}
    arm = [0, 20, 35, 45, 50, 50][f]
    b[role["hold"]] = {"r": arm * o}
    b[role["other"]] = {"r": -[0, 10, -5, -20, -30, -30][f] * o}
    drop = [0, 0.3, 0.6, 0.9, 1, 1][f]
    b["weapon"] = {"r": drop * (-arm * o + TILT * o)}
    return _pads({"bones": b}, role)


def skill(f, n, role):
    # ĐẬP ĐẤT: 0 thủ thế · 1 nhún lấy đà · 2 giơ chùy cao · 3 bật lên (đỉnh) · 4 lao xuống bổ
    # · 5 CHẠM ĐẤT (nén thân) · 6 giữ dư chấn · 7 đứng dậy. Bụi / nứt đất là VFX riêng fx_boss_slam.
    sx = [1, 1.06, 0.97, 0.95, 1.0, 1.10, 1.06, 1.02][f]
    sy = [1, 0.90, 1.04, 1.06, 1.02, 0.86, 0.92, 0.98][f]
    ry = [0, 0, -3, -12, -6, 0, 0, 0][f]                  # bật nhảy (gốc chân nhấc lên)
    by = [0, 3, -1, -2, 0, 6, 4, 1][f]
    if role["dir"] == "side":
        A = [0, 30, 125, 130, 20, -55, -50, -15][f]
        W = [SIDE_TILT, 25, 15, 14, 90, 135, 132, 65][f]
        b = {"root": {"y": ry * 0.7}, "body": {"sx": sx, "sy": sy, "r": [0, -4, -8, -10, 6, 12, 9, 3][f], "y": by},
             "head": {"r": [0, -3, -8, -10, 4, 8, 6, 2][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 20, 50, 55, 20, -40, -35, -10][f]},
             "leg_f": {"r": [0, -8, 0, -15, -10, -18, -12, -4][f]},
             "leg_b": {"r": [0, 8, 0, 15, 8, 12, 8, 2][f]}}
        z = {"weapon": [4, 4, 4, 4, 9, 9, 9, 4][f]}
        return _pads({"bones": b, "z": z}, role)
    o = role["out"]
    hold = [0, 25, 150, 160, 70, 15, 15, 10][f]
    W = [-TILT, -10, -5, -5, 120, 190, 188, 100][f]
    other = [0, 25, 130, 140, 50, 30, 28, 8][f]
    b = _hv(role, hold, other, W)
    b[role["hold"]]["sy"] = [1, 1, 0.95, 0.9, 0.95, 0.9, 0.9, 0.95][f]
    b["weapon"]["sy"] = [1, 1, 0.7, 0.6, 0.9, 0.8, 0.8, 0.9][f]
    b["root"] = {"y": ry}
    b["body"] = {"sx": sx, "sy": sy, "y": by}
    b["head"] = {"y": [0, 1, -1, -2, 0, 2, 1, 0][f]}
    b["leg_l"] = {"y": [0, 0, 0, -3, -2, 0, 0, 0][f]}
    b["leg_r"] = {"y": [0, 0, 0, -3, -2, 0, 0, 0][f]}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 4, 9, 9, 9, 4][f], role["hold"]: [5, 5, 5, 5, 10, 10, 10, 5][f]}
    return _pads({"bones": b, "z": z}, role)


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
