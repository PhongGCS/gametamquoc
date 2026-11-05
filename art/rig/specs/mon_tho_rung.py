"""
Spec rig — mon_tho_rung (Thỏ Rừng, rig 4 chân riêng). Ảnh gốc đã tách nền: art/mon/work/rgba/tho_rung_<dir>_v*.png.
Cao ~44 px trong ô 128 (STYLE_GUIDE §3). Hàng: idle 4 · walk 6 (nhảy) · attack 6 (húc đầu, 12 fps, frame 4 trúng) ·
hurt 2 · die 6 (khớp MON_ROWS của client).

Bone: root ở gốc chân (giữa đáy) · body cũng đặt ở đáy -> co giãn thân không nhấc chân · head (cổ) · tai (gốc tai) ·
chân trước / chân sau gắn root (bám đất), tự xoay khi nhảy.
"""

from pathlib import Path

RGBA = Path(__file__).resolve().parents[2] / "mon/work/rgba"
CODE = "mon_tho_rung"
H = 44

SIDE = {
    "src": str(RGBA / "tho_rung_side_v1.png"), "feet_x": 520, "height_px": H,
    "bones": {
        "root": (None, (520, 939)), "body": ("root", (520, 939)),
        "head": ("body", (640, 600)), "ear_n": ("head", (600, 350)), "ear_f": ("head", (730, 300)),
        "tail": ("body", (150, 560)),
        "hind": ("root", (420, 830)), "front_n": ("root", (565, 745)), "front_f": ("root", (720, 795)),
    },
    "parts": [
        {"name": "ear_n", "bone": "ear_n", "z": 4,
         "poly": [(450, 55), (650, 55), (650, 352), (600, 372), (560, 352), (450, 200)]},
        {"name": "ear_f", "bone": "ear_f", "z": 1,
         "poly": [(655, 35), (815, 35), (815, 302), (690, 308), (655, 250)]},
        {"name": "head", "bone": "head", "z": 5,
         "poly": [(565, 300), (955, 300), (955, 690), (800, 695), (650, 672), (565, 610), (548, 450)],
         "fills": [{"poly": [(560, 300), (700, 300), (700, 400), (560, 400)], "inpaint": True}]},
        {"name": "tail", "bone": "tail", "z": 1, "poly": [(70, 455), (150, 455), (150, 655), (70, 655)]},
        {"name": "hind", "bone": "hind", "z": 4, "poly": [(180, 795), (460, 805), (472, 930), (180, 930)]},
        {"name": "front_n", "bone": "front_n", "z": 4, "poly": [(487, 735), (657, 735), (662, 945), (487, 945)]},
        {"name": "front_f", "bone": "front_f", "z": 1, "poly": [(662, 785), (795, 785), (795, 910), (662, 910)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(540, 380), (645, 380), (645, 665), (540, 665)], "inpaint": True},
                   {"poly": [(487, 735), (657, 735), (657, 790), (487, 790)], "inpaint": True},
                   {"poly": [(300, 790), (460, 790), (460, 830), (300, 830)], "inpaint": True}]},
    ],
    "role": {"dir": "side", "legs": ()},
}


def _mirror(poly):
    return [(1024 - x, y) for x, y in poly]


_EAR_DL = [(135, 35), (365, 35), (365, 372), (300, 385), (135, 200)]
_PAW_DL = [(330, 842), (507, 842), (507, 992), (330, 992)]
_FOOT_DL = [(100, 790), (322, 790), (330, 935), (100, 935)]
DOWN = {
    "src": str(RGBA / "tho_rung_down_v2.png"), "feet_x": 512, "height_px": H,
    "bones": {
        "root": (None, (512, 985)), "body": ("root", (512, 985)),
        "head": ("body", (512, 700)), "ear_l": ("head", (325, 350)), "ear_r": ("head", (699, 350)),
        "paw_l": ("root", (420, 845)), "paw_r": ("root", (604, 845)),
        "foot_l": ("root", (280, 835)), "foot_r": ("root", (744, 835)),
    },
    "parts": [
        {"name": "ear_l", "bone": "ear_l", "z": 4, "poly": _EAR_DL},
        {"name": "ear_r", "bone": "ear_r", "z": 4, "poly": _mirror(_EAR_DL)},
        {"name": "head", "bone": "head", "z": 5,
         "poly": [(340, 300), (684, 300), (762, 420), (762, 640), (662, 722), (512, 748), (362, 722), (262, 640),
                  (262, 420)],
         "fills": [{"poly": [(262, 300), (762, 300), (762, 400), (262, 400)], "inpaint": True}]},
        {"name": "paw_l", "bone": "paw_l", "z": 4, "poly": _PAW_DL},
        {"name": "paw_r", "bone": "paw_r", "z": 4, "poly": _mirror(_PAW_DL)},
        {"name": "foot_l", "bone": "foot_l", "z": 2, "poly": _FOOT_DL},
        {"name": "foot_r", "bone": "foot_r", "z": 2, "poly": _mirror(_FOOT_DL)},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(380, 680), (644, 680), (644, 770), (380, 770)], "inpaint": True},
                   {"poly": [(330, 800), (694, 800), (694, 862), (330, 862)], "inpaint": True}]},
    ],
    "role": {"dir": "down", "legs": ()},
}

_EAR_UL = [(235, 35), (462, 35), (462, 300), (372, 350), (235, 305)]
UP = {
    "src": str(RGBA / "tho_rung_up_v1.png"), "feet_x": 512, "height_px": H,
    "bones": {
        "root": (None, (512, 988)), "body": ("root", (512, 988)),
        "head": ("body", (512, 450)), "ear_l": ("head", (400, 300)), "ear_r": ("head", (624, 300)),
        "tail": ("body", (512, 840)),
        "foot_l": ("root", (300, 880)), "foot_r": ("root", (724, 880)),
    },
    "parts": [
        {"name": "ear_l", "bone": "ear_l", "z": 0, "poly": _EAR_UL},
        {"name": "ear_r", "bone": "ear_r", "z": 0, "poly": _mirror(_EAR_UL)},
        {"name": "head", "bone": "head", "z": 1,
         "poly": [(285, 255), (739, 255), (739, 472), (620, 452), (512, 447), (404, 452), (285, 472)],
         "fills": [{"poly": [(285, 255), (739, 255), (739, 360), (285, 360)], "inpaint": True}]},
        {"name": "tail", "bone": "tail", "z": 5, "poly": [(402, 728), (622, 728), (622, 948), (402, 948)]},
        {"name": "foot_l", "bone": "foot_l", "z": 4, "poly": [(180, 848), (402, 848), (402, 998), (180, 998)]},
        {"name": "foot_r", "bone": "foot_r", "z": 4, "poly": [(622, 848), (844, 848), (844, 998), (622, 998)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [{"poly": [(330, 440), (694, 440), (694, 520), (330, 520)], "inpaint": True}]},
    ],
    "role": {"dir": "up", "legs": ()},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


# ---------------- animation (px ở 1x, độ; góc dương = chiều kim đồng hồ) ----------------

def _ears(d, a):
    """a > 0: tai xoè ra / ngả ra sau."""
    if d == "side":
        return {"ear_n": {"r": -a}, "ear_f": {"r": -a * 0.8}}
    return {"ear_l": {"r": -a}, "ear_r": {"r": a}}


def idle(f, n, role):
    d = role["dir"]
    b = {"body": {"sy": [1, 0.985, 0.97, 0.985][f], "sx": [1, 1.008, 1.015, 1.008][f]},
         "head": {"y": [0, 0.3, 0.6, 0.3][f]}}
    b.update(_ears(d, [0, 2, 5, 2][f]))          # tai giật nhẹ
    if d == "side":
        b["head"]["r"] = [0, 1, 2, 1][f]          # chun mũi
    return {"bones": b}


HOP_Y = [0, -2, -6, -5, -1, 0]
HOP_SY = [0.9, 1.08, 1.04, 1.0, 0.88, 0.96]


def walk(f, n, role):
    # Nhảy: nhún (0) -> bật (1) -> bay (2, 3) -> tiếp đất nén (4) -> hồi (5)
    d = role["dir"]
    sy = HOP_SY[f]
    b = {"root": {"y": HOP_Y[f]}, "body": {"sy": sy, "sx": 1 + (1 - sy) * 0.6}}
    b.update(_ears(d, [0, -4, 6, 10, 4, 0][f]))
    if d == "side":
        b["root"]["x"] = [0, 1, 2, 2, 1, 0][f]
        b["hind"] = {"r": -[0, 25, 35, 20, 0, 0][f]}               # đạp ra sau, mũi chân chúi xuống
        b["front_n"] = {"r": -[0, 8, 30, 38, 12, 0][f]}            # vươn tới trước
        b["front_f"] = {"r": -[0, 4, 24, 32, 8, 0][f]}
        b["head"] = {"r": [0, -3, -2, 2, 4, 1][f]}
        b["tail"] = {"r": [0, -8, -12, -6, 4, 0][f]}
    else:
        lift = [0, 0, 1, 1, 0, 0][f]
        k = "paw" if d == "down" else "foot"
        for side in ("l", "r"):
            if d == "down":
                b[f"paw_{side}"] = {"y": -1.5 * lift, "sy": [1, 0.9, 1.1, 1.1, 0.95, 1][f]}
                b[f"foot_{side}"] = {"sy": [1, 0.85, 0.9, 1, 1, 1][f], "y": 1.0 * lift}
            else:
                b[f"foot_{side}"] = {"sy": [1, 0.85, 1.1, 1.1, 0.95, 1][f], "y": 1.5 * lift}
        b["head"] = {"y": [0, -0.5, -1, -0.5, 1, 0.5][f]}
        if d == "up":
            b["tail"] = {"y": [0, 0.5, 1, 1, -0.5, 0][f]}
        del k
    return {"bones": b}


def attack(f, n, role):
    # Húc đầu: co về sau lấy đà (1, 2) -> lao tới (3 = TRÚNG, duỗi xa nhất) -> lùi về (4, 5)
    d = role["dir"]
    sy = [1, 0.9, 0.86, 1.08, 1.02, 1][f]
    b = {"body": {"sy": sy, "sx": 1 + (1 - sy) * 0.6}}
    b.update(_ears(d, [0, 8, 12, -6, -2, 0][f]))
    if d == "side":
        b["root"] = {"x": [0, -3, -5, 9, 6, 2][f], "y": [0, 0, -1, -2, 0, 0][f]}
        b["body"]["r"] = [0, -6, -9, 10, 6, 1][f]
        b["head"] = {"r": [0, -5, -8, 14, 8, 2][f]}
        b["hind"] = {"r": -[0, 0, 5, 30, 15, 0][f]}
        b["front_n"] = {"r": [0, 8, 12, -20, -10, 0][f]}
        b["front_f"] = {"r": [0, 6, 10, -16, -8, 0][f]}
    else:
        o = 1 if d == "down" else -1                  # down: lao về phía người xem (y dương)
        b["root"] = {"y": o * [0, -2, -3, 5, 3, 1][f]}
        b["head"] = {"y": o * [0, -0.3, -0.6, 0.8, 0.5, 0.2][f]}     # đầu đi gần theo thân, không lộ khe cổ
    return {"bones": b}


def hurt(f, n, role):
    d = role["dir"]
    b = {"body": {"sy": [0.88, 0.96][f], "sx": [1.07, 1.02][f]}}
    b.update(_ears(d, [14, 6][f]))
    if d == "side":
        b["root"] = {"x": [-4, -2][f]}
        b["body"]["r"] = [-8, -3][f]
        b["head"] = {"r": [-10, -4][f]}
    else:
        o = 1 if d == "down" else -1
        b["root"] = {"y": -o * [3, 1][f]}
        b["head"] = {"y": -o * [1.5, 0.5][f]}
    return {"bones": b}


def die(f, n, role):
    # Lăn ngã ra sau / sang bên, nằm bẹp (giữ frame cuối). Nhấc gốc lên để phần lưng không lọt dưới mặt đất.
    d = role["dir"]
    b = {"body": {"sy": [1, 0.9, 1, 0.95, 0.9, 0.9][f]}}
    b.update(_ears(d, [0, 12, 20, 28, 30, 30][f]))
    if d == "side":
        # lật ngửa về sau, 4 chân chổng lên (kiểu hoạt hình); quay quanh tâm thân: nhấc gốc theo góc
        import math
        ang = [0, -25, -80, -140, -175, -180][f]
        hc = 20.0                                        # nửa chiều cao thân (px 1x) — tâm quay
        a = math.radians(ang)
        b["root"] = {"r": ang, "x": -hc * math.sin(a) - [0, 1, 2, 3, 3, 3][f],
                     "y": -hc * (1 - math.cos(a)) + [0, 0, 0, 2, 4, 4][f]}
        b["hind"] = {"r": [0, 10, 25, 35, 40, 40][f]}
        b["front_n"] = {"r": [0, -10, -20, -25, -30, -30][f]}
        b["front_f"] = {"r": [0, -8, -18, -22, -26, -26][f]}
        b["head"] = {"r": [0, -4, -6, -2, 4, 4][f]}
    else:
        b["root"] = {"r": [0, 12, 40, 75, 90, 90][f], "y": -[0, 0, 4, 12, 16, 16][f], "x": -[0, 0, 2, 6, 9, 9][f]}
        for k in (("paw_l", "paw_r", "foot_l", "foot_r") if d == "down" else ("foot_l", "foot_r")):
            b[k] = {"r": [0, -10, -25, -35, -40, -40][f] * (1 if k.endswith("l") else 0.7)}
    return {"bones": b}


ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
