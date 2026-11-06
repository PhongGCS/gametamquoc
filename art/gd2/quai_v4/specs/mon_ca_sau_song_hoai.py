"""
Spec rig — mon_ca_sau_song_hoai (Cá Sấu Sông Hoài, Q2 4 chân thấp dài, vùng 4 cấp 64).
Ảnh gốc work/rgba/ca_sau_<dir>_rig.png (nano: side, down/up ref = side). Animation = của sói (art/rig/specs/mon_soi_xam.py)
chỉnh nhẹ: bước ngắn hơn, đòn = vồ đớp (frame 3 trúng như sói), đuôi quẫy mạnh hơn.
"""
import importlib.util
import math
from pathlib import Path

_A = Path(__file__).resolve().parents[3]          # art/
_sp = importlib.util.spec_from_file_location("soi", _A / "rig/specs/mon_soi_xam.py")
_m = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_m)
RGBA = Path(__file__).resolve().parents[1] / "work/rgba"
CODE = "mon_ca_sau_song_hoai"
_INP = lambda poly: {"poly": poly, "inpaint": True}  # noqa: E731

SIDE = {
    "src": str(RGBA / "ca_sau_side_rig.png"), "feet_x": 560, "height_px": 36,
    "bones": {
        "root": (None, (560, 746)), "body": ("root", (560, 746)),
        "head": ("body", (650, 480)), "tail": ("body", (320, 480)),
        "hind_n": ("root", (345, 595)), "hind_f": ("root", (455, 630)),
        "front_f": ("root", (690, 630)), "front_n": ("root", (575, 600)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
         "poly": [(615, 325), (1135, 325), (1135, 515), (900, 538), (790, 565), (700, 590), (640, 565), (615, 500)]},
        {"name": "tail", "bone": "tail", "z": 1,
         "poly": [(40, 385), (322, 385), (312, 560), (292, 615), (40, 615)]},
        {"name": "hind_n", "bone": "hind_n", "z": 2, "poly": [(282, 590), (398, 590), (398, 748), (282, 748)]},
        {"name": "hind_f", "bone": "hind_f", "z": 1, "poly": [(402, 625), (512, 625), (512, 725), (402, 725)]},
        {"name": "front_f", "bone": "front_f", "z": 1, "poly": [(642, 625), (765, 625), (765, 735), (642, 735)]},
        {"name": "front_n", "bone": "front_n", "z": 2, "poly": [(508, 598), (640, 598), (640, 750), (508, 750)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(600, 380), (730, 380), (730, 600), (600, 600)]),
                   _INP([(282, 585), (765, 585), (765, 665), (282, 665)]),
                   _INP([(285, 420), (360, 420), (360, 600), (285, 600)])]},
    ],
    "role": {"dir": "side", "legs": ()},
}

DOWN = {
    "src": str(RGBA / "ca_sau_down_rig.png"), "feet_x": 512, "height_px": 56,
    "bones": {
        "root": (None, (512, 788)), "body": ("root", (512, 788)),
        "head": ("body", (512, 420)), "tail": ("body", (640, 320)),
        "front_l": ("root", (330, 610)), "front_r": ("root", (700, 610)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 6, "cut_outline": False,
         "poly": [(300, 335), (730, 335), (742, 560), (648, 600), (645, 798), (398, 798), (396, 600), (288, 560)]},
        {"name": "tail", "bone": "tail", "z": 1, "poly": [(612, 195), (805, 195), (805, 330), (682, 348), (626, 312)]},
        {"name": "front_l", "bone": "front_l", "z": 2, "poly": [(248, 600), (395, 600), (395, 792), (248, 792)]},
        {"name": "front_r", "bone": "front_r", "z": 2, "poly": [(650, 600), (768, 600), (768, 792), (650, 792)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(300, 520), (740, 520), (740, 640), (300, 640)]),
                   _INP([(600, 250), (700, 250), (700, 350), (600, 350)])]},
    ],
    "role": {"dir": "down", "legs": ()},
}

UP = {
    "src": str(RGBA / "ca_sau_up_rig.png"), "feet_x": 512, "height_px": 64,
    "bones": {
        "root": (None, (512, 857)), "body": ("root", (512, 857)),
        "head": ("body", (512, 340)), "tail": ("body", (512, 570)),
        "hind_l": ("root", (372, 640)), "hind_r": ("root", (655, 640)),
    },
    "parts": [
        {"name": "head", "bone": "head", "z": 4, "cut_outline": False,
         "poly": [(380, 150), (650, 150), (650, 345), (380, 345)]},
        {"name": "tail", "bone": "tail", "z": 5, "poly": [(415, 560), (615, 560), (615, 866), (415, 866)]},
        {"name": "hind_l", "bone": "hind_l", "z": 1, "poly": [(318, 640), (413, 640), (413, 732), (318, 732)]},
        {"name": "hind_r", "bone": "hind_r", "z": 1, "poly": [(612, 640), (708, 640), (708, 732), (612, 732)]},
        {"name": "body", "bone": "body", "z": 3, "poly": None,
         "fills": [_INP([(380, 300), (650, 300), (650, 380), (380, 380)]),
                   _INP([(420, 560), (610, 560), (610, 720), (420, 720)]),
                   _INP([(318, 625), (708, 625), (708, 690), (318, 690)])]},
    ],
    "role": {"dir": "up", "legs": ()},
}

DIRS = {"down": DOWN, "up": UP, "side": SIDE}


def walk(f, n, role):
    fr = _m.walk(f, n, role)
    b = fr["bones"]
    ph = 2 * math.pi * f / n
    for k in ("hind_n", "hind_f", "front_n", "front_f"):
        if k in b and "r" in b[k]:
            b[k]["r"] *= 0.75
    b["tail"] = {"r": 7 * math.sin(ph + 1.2)}
    b["body"]["y"] = -1.0 * abs(math.sin(ph))
    return fr


def attack(f, n, role):
    fr = _m.attack(f, n, role)
    b = fr["bones"]
    if role["dir"] == "side":
        b["head"] = {"r": [0, -10, -16, 8, 4, 1][f]}          # há mõm ngẩng lên rồi đớp xuống
        b["tail"] = {"r": [0, -14, -20, 16, 8, 0][f]}
        b["root"]["x"] = [0, -3, -4, 9, 6, 1][f]
    return fr


def die(f, n, role):
    d = role["dir"]
    if d == "side":
        return _m.die(f, n, role)
    # down/up: không lăn (dài, chạm mép) -> nằm bẹp xuống, chân xoè ra, đầu gục, đuôi duỗi lệch
    k = [0, 0.25, 0.55, 0.85, 1, 1][f]
    o = 1 if d == "down" else -1
    b = {"body": {"sx": 1 + 0.05 * k, "r": 5 * k, "y": -2 * k},
         "head": {"r": 4 * k},
         "tail": {"r": 18 * k}}
    legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
    b[legs[0]] = {"r": 40 * k, "y": 2 * k}
    b[legs[1]] = {"r": -40 * k, "y": 2 * k}
    return {"bones": b}


ANIM_LIST = dict(_m.ANIM_LIST)
ANIM_LIST["die"] = (6, 10, False, die)
ANIM_LIST["walk"] = (6, 10, True, walk)
ANIM_LIST["attack"] = (6, 12, False, attack)
ANIMS = {d: ANIM_LIST for d in DIRS}
