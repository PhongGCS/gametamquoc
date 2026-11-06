"""
Spec rig — boss_lu_bo (Lữ Bố cưỡi Xích Thố, Hổ Lao Quan; ô 256, NGƯỜI LIỀN NGỰA trong 1 sheet, pivot = đáy chân ngựa
(128, 248)). Ảnh gốc: art/gd2/boss/work/rgba/lb_<dir>_v1.png (896×1200) — sinh từ ảnh mount_xich_tho (art/mount/work/rgba,
làm ref, giữ đúng ngựa) + người cưỡi; dựng lại rig ngựa theo art/mount/specs/mount_common.py:
xương `body` đặt ở yên, ngựa chỉ xoay / co quanh yên, chân nước kiệu chéo cặp, đầu gật, đuôi vẫy.
Người cưỡi là con của `body` (xương `rider`), tự nhún riêng; 2 lông trĩ xương riêng (lắc theo đà).

Góc (Godot, y xuống): dương = chiều kim đồng hồ. Góc thế giới của kích W: 0 = mũi kích hướng lên, 90 = sang phải.
Down/up: góc ghi cho tay cầm bên trái màn hình (o = +1), nhân o để lật cho hướng up.
Hàng skill = QUÉT KÍCH XUNG PHONG: ngựa chồm lên, giơ kích, lao tới quét ngang (frame 5 trúng) — VFX quét riêng
`fx_boss_quet_kich` (vệt chém cung tròn), bụi vó ngựa `fx_boss_bui_vo` (tuỳ chọn).
"""

import math
from pathlib import Path

B = Path(__file__).resolve().parents[1]          # art/gd2/lubo_fix/
RGBA = B / "work/rgba"
JI = str(RGBA / "lb_halberd_v1.png")

# --- lubo_fix (AD 2026-11-06): lông trĩ mảnh (tools/fix_plume.py -> lb_<dir>_v2.png), ngựa lộ rõ hơn ở down/up.
# Ảnh v2 thấp/cao hơn v1 (lông mới) -> height_px bù để TỈ LỆ NGỰA giữ như bản cũ (x HORSE_UP ở down/up),
# người cưỡi (xương rider + con) thu RIDER_K quanh yên ở down/up.
RIDER_K = {"down": 0.85, "up": 0.85, "side": 1.0}
HORSE_UP = {"down": 1.12, "up": 1.12, "side": 1.0}


def _fig_h(p):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(p))[..., 3] > 127
    ys = np.nonzero(a.any(1))[0]
    return ys.max() - ys.min() + 1


def _hpx(d, old):
    return old * _fig_h(RGBA / f"lb_{d}_v2.png") / _fig_h(RGBA / f"lb_{d}_v1.png") * HORSE_UP[d]
CODE = "boss_lu_bo"
JI_H, JI_GRIP = 0.62, 0.55                       # kích dài 0.62 chiều cao cả khối, cầm giữa cán
TILT = 8                                          # down/up: lúc nghỉ kích dựng đứng, ngả ra ngoài 8°
SIDE_TILT = 50                                    # ngang: kích chĩa lên-ra trước 50° (thế thủ)
_INP = lambda poly: {"poly": poly, "inpaint": True}  # noqa: E731

PLUME_L = [(150, 55), (415, 55), (415, 245), (300, 270), (292, 420), (268, 545), (150, 545)]
PLUME_R = [(745, 55), (485, 55), (485, 245), (600, 270), (608, 420), (632, 545), (745, 545)]

DOWN = {
    "src": str(RGBA / "lb_down_v2.png"),
    "feet_x": 450, "height_px": _hpx("down", 222), "leg_squeeze": 0,
    "bones": {
        "root": (None, (450, 1125)),
        "body": ("root", (450, 830)),
        "hhead": ("body", (450, 700)),
        "rider": ("body", (450, 800)),
        "head": ("rider", (450, 505)),
        "plume_l": ("head", (405, 240)),
        "plume_r": ("head", (495, 240)),
        "arm_l": ("rider", (270, 575)),
        "arm_r": ("rider", (630, 575)),
        "weapon": ("arm_l", (205, 668)),
        "front_l": ("root", (385, 1000)),
        "front_r": ("root", (515, 1000)),
    },
    "parts": [
        {"name": "plume_l", "bone": "plume_l", "z": 7, "poly": PLUME_L},
        {"name": "plume_r", "bone": "plume_r", "z": 7, "poly": PLUME_R},
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(292, 120), (608, 120), (608, 505), (540, 525), (450, 540), (360, 525), (292, 505)]},
        {"name": "arm_l", "bone": "arm_l", "z": 6,
         "poly": [(155, 560), (262, 528), (305, 600), (272, 642), (242, 705), (155, 705)]},
        {"name": "arm_r", "bone": "arm_r", "z": 6,
         "poly": [(745, 560), (638, 528), (595, 600), (628, 642), (658, 705), (745, 705)]},
        {"name": "hhead", "bone": "hhead", "z": 5, "cut_outline": False,
         "poly": [(355, 650), (545, 650), (548, 720), (566, 830), (548, 932), (352, 932), (334, 830), (352, 720)]},
        {"name": "front_l", "bone": "front_l", "z": 0, "poly": [(338, 1005), (425, 1005), (425, 1130), (338, 1130)]},
        {"name": "front_r", "bone": "front_r", "z": 0, "poly": [(475, 1005), (562, 1005), (562, 1130), (475, 1130)]},
        {"name": "rider", "bone": "rider", "z": 3,
         "poly": [(150, 470), (750, 470), (750, 905), (150, 905)],
         "fills": [_INP([(225, 528), (312, 528), (305, 705), (238, 705)]),
                   _INP([(675, 528), (588, 528), (595, 705), (662, 705)]),
                   _INP([(355, 470), (545, 470), (545, 545), (355, 545)]),
                   _INP([(355, 650), (545, 650), (545, 830), (355, 830)])]},
        {"name": "horse", "bone": "body", "z": 1, "poly": None,
         "fills": [_INP([(300, 850), (600, 850), (600, 912), (300, 912)]),
                   _INP([(338, 985), (562, 985), (562, 1012), (338, 1012)])]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": JI, "height_frac": JI_H, "grip_frac": JI_GRIP,
         "bake_rot": -TILT},
    ],
    "role": {"dir": "down", "hold": "arm_l", "other": "arm_r", "out": 1, "legs": ("front_l", "front_r"),
             "hlegs": ("front_l", "front_r"), "pads": {}},
}

UP = {
    "src": str(RGBA / "lb_up_v2.png"),
    "feet_x": 450, "height_px": _hpx("up", 208), "leg_squeeze": 0,
    "bones": {
        "root": (None, (450, 1062)),
        "body": ("root", (450, 780)),
        "tail": ("body", (455, 792)),
        "rider": ("body", (450, 760)),
        "head": ("rider", (450, 485)),
        "plume_l": ("head", (405, 240)),
        "plume_r": ("head", (495, 240)),
        "arm_l": ("rider", (270, 575)),
        "arm_r": ("rider", (630, 575)),
        "weapon": ("arm_r", (690, 668)),
        "hind_l": ("root", (390, 995)),
        "hind_r": ("root", (512, 995)),
    },
    "parts": [
        {"name": "plume_l", "bone": "plume_l", "z": 7, "poly": PLUME_L},
        {"name": "plume_r", "bone": "plume_r", "z": 7, "poly": PLUME_R},
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(295, 120), (605, 120), (605, 498), (295, 498)]},
        {"name": "arm_l", "bone": "arm_l", "z": 6,
         "poly": [(155, 560), (245, 522), (302, 560), (300, 622), (242, 705), (155, 705)]},
        {"name": "arm_r", "bone": "arm_r", "z": 6,
         "poly": [(745, 560), (655, 522), (598, 560), (600, 622), (658, 705), (745, 705)]},
        {"name": "tail", "bone": "tail", "z": 2,
         "poly": [(402, 792), (505, 792), (510, 900), (494, 1000), (455, 1028), (412, 992), (400, 900)]},
        {"name": "hind_l", "bone": "hind_l", "z": 0, "poly": [(352, 998), (428, 998), (428, 1066), (352, 1066)]},
        {"name": "hind_r", "bone": "hind_r", "z": 0, "poly": [(475, 998), (548, 998), (548, 1066), (475, 1066)]},
        {"name": "rider", "bone": "rider", "z": 3,
         "poly": [(150, 470), (750, 470), (750, 905), (562, 905), (556, 760), (522, 690), (450, 668), (378, 690),
                  (344, 760), (338, 905), (150, 905)],
         "fills": [_INP([(228, 525), (312, 525), (305, 705), (240, 705)]),
                   _INP([(672, 525), (588, 525), (595, 705), (660, 705)]),
                   _INP([(330, 470), (570, 470), (570, 520), (330, 520)])]},
        {"name": "horse", "bone": "body", "z": 1, "poly": None,
         "fills": [_INP([(402, 792), (505, 792), (510, 900), (494, 1000), (455, 1028), (412, 992), (400, 900)]),
                   _INP([(352, 980), (548, 980), (548, 1004), (352, 1004)]),
                   _INP([(340, 660), (560, 660), (560, 720), (340, 720)])]},
        {"name": "weapon", "bone": "weapon", "z": 4, "image": JI, "height_frac": JI_H, "grip_frac": JI_GRIP,
         "bake_rot": -TILT, "flip": True},
    ],
    "role": {"dir": "up", "hold": "arm_r", "other": "arm_l", "out": -1, "legs": ("hind_r", "hind_l"),
             "hlegs": ("hind_l", "hind_r"), "pads": {}},
}

SIDE = {
    "src": str(RGBA / "lb_side_v2.png"),
    "feet_x": 410, "height_px": _hpx("side", 222), "leg_squeeze": 0,
    "bones": {
        "root": (None, (410, 1066)),
        "body": ("root", (370, 800)),
        "hhead": ("body", (585, 720)),
        "tail": ("body", (208, 760)),
        "rider": ("body", (370, 780)),
        "head": ("rider", (450, 485)),
        "plume": ("head", (420, 190)),
        "arm_f": ("rider", (340, 575)),     # tay xa (sau thân)
        "arm_n": ("rider", (320, 570)),     # tay gần, cầm kích
        "weapon": ("arm_n", (262, 668)),
        "hind_n": ("body", (232, 922)),     # side: chân là con của thân (ngựa chồm)
        "hind_f": ("body", (345, 918)),
        "front_n": ("body", (500, 918)),
        "front_f": ("body", (585, 908)),
    },
    "parts": [
        # lubo_fix: mũ phóng 1.3 -> đầu lấy trước (đa giác cao tới y 95), lông lấy phần còn lại
        {"name": "head", "bone": "head", "z": 8,
         "poly": [(250, 130), (305, 130), (312, 95), (540, 95), (610, 130), (610, 520), (545, 528), (470, 502),
                  (400, 482), (330, 472), (300, 420), (250, 300)]},
        {"name": "plume", "bone": "plume", "z": 7,
         "poly": [(0, 0), (520, 0), (520, 150), (345, 188), (262, 208), (255, 320), (160, 470), (150, 545),
                  (0, 545)]},
        {"name": "arm_n", "bone": "arm_n", "z": 6,
         "poly": [(212, 600), (258, 558), (300, 535), (348, 558), (342, 622), (306, 706), (212, 706)]},
        {"name": "hhead", "bone": "hhead", "z": 2, "cut_outline": False,
         "poly": [(565, 470), (830, 470), (830, 795), (640, 795), (585, 755), (565, 705)]},
        {"name": "tail", "bone": "tail", "z": 2,
         "poly": [(95, 715), (210, 715), (210, 995), (95, 995)]},
        {"name": "hind_n", "bone": "hind_n", "z": 0, "poly": [(185, 922), (278, 922), (278, 1075), (185, 1075)]},
        {"name": "hind_f", "bone": "hind_f", "z": 0, "poly": [(292, 918), (402, 918), (402, 1075), (292, 1075)]},
        {"name": "front_n", "bone": "front_n", "z": 0, "poly": [(452, 918), (546, 918), (546, 1080), (452, 1080)]},
        {"name": "front_f", "bone": "front_f", "z": 0, "poly": [(546, 908), (628, 908), (628, 1072), (546, 1072)]},
        {"name": "rider", "bone": "rider", "z": 4,
         "poly": [(60, 488), (330, 468), (548, 502), (522, 545), (487, 600), (463, 660), (450, 706), (446, 884),
                  (288, 888), (278, 742), (60, 752)],
         "fills": [_INP([(215, 535), (352, 535), (352, 706), (215, 706)]),
                   _INP([(400, 470), (550, 470), (550, 530), (400, 530)])]},
        {"name": "arm_f", "bone": "arm_f", "z": 3, "copy_of": "arm_n", "darken": 0.72},
        {"name": "horse", "bone": "body", "z": 1, "poly": None,
         "fills": [_INP([(540, 600), (700, 600), (700, 800), (540, 800)]),
                   _INP([(185, 890), (628, 890), (628, 935), (185, 935)]),
                   _INP([(285, 700), (455, 700), (455, 890), (285, 890)]),
                   _INP([(190, 740), (240, 740), (240, 960), (190, 960)])]},
        {"name": "weapon", "bone": "weapon", "z": 9, "image": JI, "height_frac": JI_H, "grip_frac": JI_GRIP,
         "bake_rot": SIDE_TILT},
    ],
    "role": {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": (),
             "hlegs": ("hind_n", "hind_f", "front_n", "front_f"), "pads": {}},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


# ------------------------------------------------------------------ animation
LEG, HOOF = 33.0, 8.0     # chân ngựa ở 1x (hông -> móng), nửa bề ngang móng


def _wpn(role, W, A):
    if role["dir"] == "side":
        return W - A - SIDE_TILT
    return W - A + TILT * role["out"]


def _hv(role, hold, other, W):
    o = role["out"]
    A = hold * o
    return {role["hold"]: {"r": A}, role["other"]: {"r": -other * o}, "weapon": {"r": _wpn(role, W * o, A)}}


def _plumes(b, role, r, lag=0.0):
    """Lông trĩ: side 1 xương; down/up 2 xương lắc đối xứng (r > 0 = 2 ngọn toả ra ngoài)."""
    if role["dir"] == "side":
        b["plume"] = {"r": r}
    else:
        b["plume_l"] = {"r": -r + lag}
        b["plume_r"] = {"r": r + lag}
    return b


def _trot(b, role, ph, amp=1.0):
    """Nước kiệu như mount_common: chân chéo đi cặp; móng được bù để giữ trên mặt đất."""
    d = role["dir"]
    s, c = math.sin(ph), math.cos(ph)
    if d == "side":
        a = 20 * amp
        for legs, sign, lift in ((("hind_n", "front_f"), 1, max(0.0, -c)), (("hind_f", "front_n"), -1, max(0.0, c))):
            r = sign * a * s
            rr = math.radians(abs(r))
            drop = LEG * (1 - math.cos(rr)) - HOOF * math.sin(rr)
            for lg in legs:
                b[lg] = {"r": r, "y": drop * (1 - lift) - 4 * lift * amp, "sy": 1 - 0.06 * lift}
        b["hhead"] = {"r": 3 * math.sin(2 * ph)}
        b["tail"] = {"r": 9 * math.sin(ph + 1.2)}
    else:
        l0, l1 = role["hlegs"]
        fl, fr = max(0.0, s), max(0.0, -s)
        b[l0] = {"y": -6 * fl * amp, "sy": 1 - 0.1 * fl}
        b[l1] = {"y": -6 * fr * amp, "sy": 1 - 0.1 * fr}
        if d == "down":
            b["hhead"] = {"y": 1.2 * math.sin(2 * ph)}
        else:
            b["tail"] = {"r": 6 * math.sin(ph + 1.2)}
    return b


def idle(f, n, role):
    k = [0, 1, 2, 1][f]
    b = {"body": {"sy": 1 - 0.006 * k, "sx": 1 + 0.004 * k},
         "rider": {"y": -[0, 0.5, 1.5, 0.5][f]}, "head": {"y": [0, 0, -0.5, 0][f]}}
    if role["dir"] == "side":
        b["hhead"] = {"r": [0, 1, 2, 1][f]}
        b["tail"] = {"r": [0, 4, 7, 4][f]}
        b["arm_n"] = {"r": [0, 1, 2, 1][f]}
    elif role["dir"] == "down":
        b["hhead"] = {"y": 0.4 * k}
    else:
        b["tail"] = {"r": [0, 3, 5, 3][f]}
    return {"bones": _plumes(b, role, [0, 1.5, 3, 1.5][f])}


def walk(f, n, role):
    ph = 2 * math.pi * f / n
    b = {"rider": {"y": -2 * abs(math.sin(ph))}, "head": {"y": 0.6 * math.sin(2 * ph)}}
    if role["dir"] == "side":
        b["body"] = {"r": 1.0 * math.sin(2 * ph)}
        b["arm_n"] = {"r": 3 * math.sin(ph)}
    else:
        b["body"] = {"r": 1.0 * math.sin(ph)}
    _trot(b, role, ph)
    return {"bones": _plumes(b, role, 3 + 3 * math.sin(2 * ph + 0.8), lag=0)}


def attack(f, n, role):
    # QUÉT KÍCH: 0 thủ thế · 1-2 vung kích ra sau (lấy đà) · 3 quét · 4 TRÚNG ĐÒN (quét hết tầm) · 5 thu về
    if role["dir"] == "side":
        A = [0, 40, 70, -20, -40, -15][f]                 # dương = tay ra sau / lên
        W = [SIDE_TILT, -35, -60, 70, 105, 60][f]
        b = {"rider": {"r": [0, -4, -7, 4, 6, 2][f], "x": [0, -1, -2, 2, 3, 1][f]},
             "head": {"r": [0, -2, -4, 2, 4, 1][f]},
             "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
             "arm_f": {"r": [0, 10, 20, -15, -25, -8][f]},
             "body": {"r": [0, -1.5, -2.5, 1, 2, 0.5][f]}, "hhead": {"r": [0, -2, -3, 3, 4, 1][f]}}
        return {"bones": _plumes(b, role, [0, -6, -10, 8, 12, 4][f]), "z": {"weapon": [9, 5, 2, 9, 9, 9][f]}}
    o = role["out"]
    hold = [0, 30, 60, 40, 20, 10][f]
    W = [-TILT, -40, -20, 120, 175, 150][f]
    b = _hv(role, hold, [0, 10, 15, 0, -10, 0][f], W)
    b["weapon"]["sy"] = [1, 1, 1, 0.85, 0.7, 0.85][f]
    b["rider"] = {"r": [0, -3, -5, 3, 5, 1][f] * o, "y": [0, 0, -1, 0, 1, 0][f]}
    b["head"] = {"r": [0, -2, -3, 2, 3, 1][f] * o}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 9, 9, 9][f], role["hold"]: [6, 6, 6, 10, 10, 10][f]}
    return {"bones": _plumes(b, role, [0, 3, 6, -4, -6, 0][f], lag=[0, 4, 8, -6, -10, -2][f] * o), "z": z}


def hurt(f, n, role):
    b = {"rider": {"y": [-2, -1][f], "r": ([-6, -3][f] if role["dir"] == "side" else 0)},
         "head": {"r": [-6, -2][f] if role["dir"] == "side" else [4, 2][f] * role["out"]},
         "body": {"sy": [0.97, 0.99][f]}}
    if role["dir"] == "side":
        b["arm_n"] = {"r": [15, 8][f]}
        b["hhead"] = {"r": [-6, -3][f]}
    else:
        o = role["out"]
        b[role["hold"]] = {"r": [8, 4][f] * o}
        b[role["other"]] = {"r": -[14, 6][f] * o}
        b["weapon"] = {"r": -[8, 4][f] * o}
    return {"bones": _plumes(b, role, [8, 4][f])}


def die(f, n, role):
    # Ngựa khuỵu chân trước rồi nằm phục; người gục về trước, kích rơi khỏi tay nằm ngang trên đất.
    sink = [0, 0.1, 0.35, 0.7, 1, 1][f] * {"down": 16, "up": 9, "side": 20}[role["dir"]]   # px 1x: hạ theo độ gập chân
    leg_sy = [1, 0.95, 0.78, 0.55, 0.38, 0.38][f]
    b = {}
    if role["dir"] == "side":
        b["root"] = {"y": 0}
        b["body"] = {"r": [0, -4, 4, 6, 3, 3][f], "y": sink}
        for lg in ("hind_n", "hind_f", "front_n", "front_f"):
            b[lg] = {"sy": leg_sy, "r": [0, 5, 25, 55, 80, 80][f] * (1 if lg.startswith("front") else -1)}
        b["hhead"] = {"r": [0, -8, 6, 14, 22, 22][f]}
        b["tail"] = {"r": [0, 8, 4, -6, -10, -10][f]}
        b["rider"] = {"r": [0, -8, 4, 12, 18, 18][f], "y": [0, -2, 0, 2, 4, 4][f]}
        b["head"] = {"r": [0, -6, 6, 12, 16, 16][f]}
        arm = [0, 30, 50, 70, 75, 75][f]
        b["arm_n"] = {"r": arm}
        b["arm_f"] = {"r": [0, 20, 35, 50, 55, 55][f]}
        rr = b["body"]["r"] + b["rider"]["r"]
        Wt = [SIDE_TILT, 30, 70, 85, 90, 90][f]
        b["weapon"] = {"r": Wt - rr - arm - SIDE_TILT}
        return {"bones": _plumes(b, role, [0, -8, 6, 14, 18, 18][f]), "z": {"weapon": [9, 9, 9, 9, 9, 9][f]}}
    o = role["out"]
    b["body"] = {"y": sink, "sy": [1, 1, 0.98, 0.96, 0.95, 0.95][f]}
    for lg in role["hlegs"]:
        b[lg] = {"sy": leg_sy}
    b["rider"] = {"y": [0, -2, 0, 3, 5, 5][f], "r": [0, 3, -6, -14, -18, -18][f] * o, "sy": [1, 1, 0.97, 0.94, 0.92, 0.92][f]}
    b["head"] = {"y": [0, 0, 3, 6, 8, 8][f], "r": [0, 3, -6, -10, -12, -12][f] * o}
    arm = [0, 15, 35, 55, 65, 65][f]
    b[role["hold"]] = {"r": arm * o}
    b[role["other"]] = {"r": -[0, 5, 15, 25, 30, 30][f] * o}
    if role["dir"] == "down":
        b["hhead"] = {"y": [0, 1, 6, 12, 16, 16][f], "sy": [1, 1, 0.97, 0.94, 0.92, 0.92][f]}
    else:
        b["tail"] = {"r": [0, 4, 0, -4, -6, -6][f]}
    Wt = [-TILT, -15, 30, 120, 170, 170][f]
    rr = b["rider"]["r"]
    b["weapon"] = {"r": Wt * o - rr - arm * o + TILT * o, "sy": [1, 1, 0.9, 0.75, 0.6, 0.6][f]}
    z = {"weapon": [4, 4, 9, 9, 9, 9][f]} if role["dir"] == "down" else {}
    return {"bones": _plumes(b, role, [0, 4, -4, -8, -10, -10][f]), "z": z}


def skill(f, n, role):
    # QUÉT KÍCH XUNG PHONG: 0 thủ thế · 1 ngựa chồm lên, kích giơ cao · 2 đỉnh chồm, kích vung ra sau
    # · 3 lao xuống quét · 4 quét ngang · 5 TRÚNG (quét hết tầm; VFX fx_boss_quet_kich) · 6 dư đà · 7 thu về
    ph = [0, 0, 0, 1, 2, 3, 4, 5][f] * 2 * math.pi / 6
    if role["dir"] == "side":
        b = {"body": {"r": [0, -7, -10, 3, 4, 4, 2, 0][f], "x": [0, -1, -2, 3, 6, 7, 5, 2][f],
                      "y": [0, -4, -6, -1, -1, -1, 0, 0][f]}}
        A = [0, 70, 85, 30, -30, -55, -45, -10][f]
        W = [SIDE_TILT, 10, -5, 40, 95, 120, 105, 60][f]
        b.update({"rider": {"r": [0, -2, -3, 4, 8, 10, 6, 2][f]},
                  "head": {"r": [0, -2, -3, 2, 6, 6, 4, 1][f]},
                  "arm_n": {"r": A}, "weapon": {"r": _wpn(role, W, A)},
                  "arm_f": {"r": [0, 20, 30, -10, -25, -30, -20, -5][f]},
                  "hhead": {"r": [0, -8, -12, 4, 6, 6, 3, 0][f]}})
        if f in (1, 2):                                    # chồm: 2 chân trước co lên, chân sau trụ
            for lg in ("front_n", "front_f"):
                b[lg] = {"r": [0, -35, -50][f], "sy": [1, 0.85, 0.8][f]}
            for lg in ("hind_n", "hind_f"):
                b[lg] = {"r": [0, -10, -14][f]}
            b["tail"] = {"r": [0, 12, 18][f]}
        else:
            _trot(b, role, ph, amp=1.2 if 3 <= f <= 6 else 0.5)
        z = {"weapon": [9, 5, 2, 9, 9, 9, 9, 9][f]}
        return {"bones": _plumes(b, role, [0, 12, 18, -8, -14, -16, -10, -2][f]), "z": z}
    o = role["out"]
    hold = [0, 70, 85, 30, -10, -20, -10, 5][f]
    W = [-TILT, -15, -40, 50, 110, 150, 140, 20][f]
    b = _hv(role, hold, [0, 20, 25, 0, -10, -15, -10, 0][f], W)
    b["weapon"]["sy"] = [1, 1, 1, 0.9, 0.8, 0.75, 0.8, 0.95][f]
    b["body"] = {"y": [0, -4, -6, 0, 1, 1, 0, 0][f], "sy": [1, 1.03, 1.05, 0.97, 0.98, 0.98, 1, 1][f]}
    b["rider"] = {"r": [0, -2, -4, 3, 5, 6, 4, 1][f] * o, "y": [0, -1, -2, 1, 2, 2, 1, 0][f]}
    b["head"] = {"r": [0, -2, -3, 2, 3, 3, 2, 0][f] * o}
    if f in (1, 2):
        for lg in role["hlegs"]:
            b[lg] = {"y": [0, -8, -12][f] if role["dir"] == "down" else 0, "sy": [1, 0.9, 0.85][f]}
    else:
        _trot(b, role, ph, amp=1.2 if 3 <= f <= 6 else 0.5)
    if role["dir"] == "down":
        b["hhead"] = {"y": [0, -6, -9, 2, 2, 2, 1, 0][f]}
    z = {}
    if role["dir"] == "down":
        z = {"weapon": [4, 4, 4, 9, 9, 9, 9, 4][f], role["hold"]: [6, 6, 6, 10, 10, 10, 10, 6][f]}
    return {"bones": _plumes(b, role, [0, 6, 10, -6, -10, -12, -8, 0][f],
                             lag=[0, 6, 10, -8, -12, -14, -8, 0][f] * o), "z": z}


# Thứ tự hàng khớp BOSS_ROWS trong client/scripts/sprite_sheet.gd
ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die),
    "skill": (8, 10, False, skill),
}


def _rider_scaled(fn):
    """lubo_fix: thu người cưỡi quanh yên (RIDER_K) ở mọi frame, để ngựa lộ rõ."""
    def g(f, n, role):
        out = fn(f, n, role)
        k = RIDER_K[role["dir"]]
        if k != 1.0:
            r = dict(out["bones"].get("rider", {}))
            r["sx"] = r.get("sx", 1.0) * k
            r["sy"] = r.get("sy", 1.0) * k
            out["bones"]["rider"] = r
        if role["dir"] == "up":                      # móng đúng sát ngưỡng "nâng 0.5 px" -> nâng sẵn, Godot/Python khớp
            rt = dict(out["bones"].get("root", {}))
            rt["y"] = rt.get("y", 0.0) - 0.5
            out["bones"]["root"] = rt
        return out
    return g


ANIM_LIST = {a: (nf, fps, loop, _rider_scaled(fn)) for a, (nf, fps, loop, fn) in ANIM_LIST.items()}
ANIMS = {d: ANIM_LIST for d in DIRS}
