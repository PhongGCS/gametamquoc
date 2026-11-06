"""
Spec rig NGỰA của mon_ha_hau_uyen (HR tinh anh) — rig Ngựa Nâu (art/mount/specs/mount_common.py, chỉ đọc) nhưng ảnh = NGỰA BẠCH CHẤM (trắng xám, chấm xám thép)
(work/rgba/ngua_bach_*, tô lại từ ngua_nau bằng tools/recolor_bach.py, cùng đường cắt / điểm yên) + thêm animation cho 5 hàng quái: idle 4 · walk 6 · attack 6 · hurt 2 · die 6.
Xương "body" = điểm yên: attack/hurt chỉ xoay thân quanh yên; die hạ root (yên tụt xuống) + gập chân.
Dựng bằng art/mount/tools/rig_build.py (ô 640×512 = 4x 160×128), project Godot riêng godot_ngua/.
"""
import math
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "mount/specs"))
from mount_common import FG, dirs, idle, walk  # noqa: E402,F401

CODE = "hr_hhu_ngua"
DIRS = dirs("ngua_nau")
_RG = Path(__file__).resolve().parents[1] / "work/rgba"
for _D in DIRS.values():
    _D["src"] = str(_RG / Path(_D["src"]).name.replace("ngua_nau", "ngua_bach"))


def attack(f, n, role):
    """Chồm nhẹ (0-2) rồi dồn tới (3-4) cùng nhịp bắn cung của người cưỡi, về thế (5)."""
    d = role["dir"]
    if d == "side":
        lift = [0, 0.5, 1, 0.3, 0, 0][f]
        b = {"body": {"r": [0, -4, -7, 3, 5, 1][f]},
             "head": {"r": [0, -6, -10, 6, 8, 2][f]},
             "tail": {"r": [0, 6, 10, -4, -8, 0][f]},
             "front_n": {"r": -28 * lift, "y": -3 * lift}, "front_f": {"r": -18 * lift, "y": -3 * lift},
             "hind_n": {"r": [0, 0, 0, 8, 10, 3][f]}, "hind_f": {"r": [0, 0, 0, -6, -8, -2][f]}}
        return {"bones": b}
    s = [0, 1, 2, -1, -1.5, 0][f]
    legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
    lift = [0, 0.6, 1, 0.2, 0, 0][f]
    b = {"body": {"sy": 1 + 0.01 * s, "sx": 1 - 0.006 * s},
         "head": {"y": -1.2 * s if d == "down" else 0},
         legs[0]: {"y": -5 * lift, "sy": 1 - 0.1 * lift}, legs[1]: {"y": -5 * lift, "sy": 1 - 0.1 * lift}}
    if d == "up":
        b["tail"] = {"r": [0, 5, 8, -5, -7, 0][f]}
    return {"bones": b}


def hurt(f, n, role):
    d = role["dir"]
    if d == "side":
        return {"bones": {"body": {"r": [-3, -1][f]}, "head": {"r": [-9, -4][f]}, "tail": {"r": [10, 4][f]}}}
    return {"bones": {"body": {"r": [2, 1][f], "sy": [0.985, 0.995][f]},
                      "head": {"y": [-1.5, -0.5][f] if d == "down" else 0}}}


def die(f, n, role):
    """Khuỵu chân trước (1-2) -> khuỵu chân sau (3) -> nằm (4-5). Root hạ xuống, chân gập nằm ngang dưới thân."""
    d = role["dir"]
    k = [0, 0.15, 0.4, 0.7, 1, 1][f]
    if d == "side":
        fk = [0, 0.4, 0.9, 1, 1, 1][f]           # chân trước gập trước
        hk = [0, 0, 0.3, 0.8, 1, 1][f]
        b = {"root": {"y": 11 * k},
             "body": {"r": [0, -3, 6, 4, 1, 0][f]},
             "head": {"r": [0, -8, 10, 25, 35, 36][f]},
             "tail": {"r": [0, 8, 4, -6, -12, -12][f]},
             "front_n": {"r": 70 * fk, "sy": 1 - 0.25 * fk}, "front_f": {"r": 80 * fk, "sy": 1 - 0.3 * fk},
             "hind_n": {"r": -70 * hk, "sy": 1 - 0.25 * hk}, "hind_f": {"r": -80 * hk, "sy": 1 - 0.3 * hk}}
        return {"bones": b}
    legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
    b = {"root": {"y": 4 * k},
         "body": {"r": [0, 2, -3, -6, -8, -8][f], "sy": 1 - 0.18 * k, "sx": 1 + 0.04 * k},
         legs[0]: {"y": -15 * k, "sy": 1 - 0.75 * k, "r": 25 * k},
         legs[1]: {"y": -15 * k, "sy": 1 - 0.75 * k, "r": -25 * k}}
    if d == "down":
        b["head"] = {"y": 4 * k}
    else:
        b["tail"] = {"r": [0, 5, -5, -10, -12, -12][f]}
    return {"bones": b}


def skill(f, n, role):
    """Xung phong 8f: chồm lấy đà (0-1) -> phi nước đại (2-5, chân nhanh, thân chúi tới) -> dồn tới lúc chém (6) -> về (7)."""
    if f <= 1:
        return attack([1, 2][f], 6, role)
    if f >= 6:
        return attack([4, 5][f - 6], 6, role)
    fr = walk([1, 2, 4, 5][f - 2], 6, role)
    b = fr["bones"]
    if role["dir"] == "side":
        b["body"] = {"r": b["body"].get("r", 0) + 3}
        b["head"] = {"r": b["head"].get("r", 0) + 6}
        for lg in ("front_n", "front_f", "hind_n", "hind_f"):
            if lg in b:
                b[lg]["r"] = b[lg]["r"] * 1.35
    return fr


ANIM_LIST = {
    "idle": (4, 10, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die),
    "skill": (8, 12, False, skill),
}
ANIMS = {d: ANIM_LIST for d in DIRS}
