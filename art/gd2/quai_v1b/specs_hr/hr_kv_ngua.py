"""hr_kv_ngua — NGỰA của mon_khan_vang_ky_binh (HR tinh anh). Rig = art/mount/specs/mount_common.py (Ngựa Nâu, cùng xương,
cùng điểm yên (80,58) ô 160×128), ảnh = ngua_nau tô chăn yên vàng (tools/ngua_vang.py).
Thêm hàng: attack 6 · hurt 2 · die 6 (khuỵu gối, thân hạ) · skill 8 (xung phong: chồm lên rồi phi tới).
QUY ƯỚC để ghép người: chỉ dịch root/body bằng x,y và xoay body quanh ĐIỂM YÊN -> HR_SADDLE(dir, anim, f) trả
(dx, dy, góc) của yên ở 1x để đặt người cưỡi (tools/hr_compose.py)."""
import importlib.util
import math
from pathlib import Path

Q = Path(__file__).resolve().parents[1]; ART = Q.parents[1]
_s = importlib.util.spec_from_file_location("mount_common", ART / "mount/specs/mount_common.py")
MC = importlib.util.module_from_spec(_s); _s.loader.exec_module(MC)

CODE = "hr_kv_ngua"
DIRS = MC.dirs("ngua_vang")
for _d, _D in DIRS.items():
    _D["src"] = str(Q / f"work/rgba/ngua_vang_{_d}.png")
FG = MC.FG


def _o(d):
    return 1 if d == "down" else -1


def attack(f, n, role):
    d = role["dir"]
    if d == "side":
        return {"bones": {"root": {"x": [0, -1, -2, 2, 3, 1][f]}, "body": {"r": [0, -1, -2, 2, 3, 1][f]},
                          "head": {"r": [0, -3, -5, 5, 6, 2][f]}, "tail": {"r": [0, 4, 6, -3, -5, 0][f]}}}
    if d == "down":   # chồm: nhấc cả root lên; hạ chỉ ở body (móng không lòi đáy)
        b = {"root": {"y": [0, -0.5, -1, 0, 0, 0][f]}, "body": {"y": [0, 0, 0, 1, 1.5, 0.5][f]}, "head": {"y": [0, -0.5, -1, 1, 1, 0.3][f]}}
    else:
        b = {"root": {"y": -[0, 0.5, 1, 0.5, 1, 0.3][f]}, "head": {"y": 0}}
    if d == "up":
        b["tail"] = {"r": [0, 3, 5, -3, -4, 0][f]}
    return {"bones": b}


def hurt(f, n, role):
    d = role["dir"]
    if d == "side":
        return {"bones": {"root": {"x": [-2, -1][f]}, "body": {"r": [-3, -1][f]}, "head": {"r": [-8, -4][f]},
                          "tail": {"r": [8, 4][f]}}}
    b = {"root": {"y": -[1, 0.5][f]}, "body": {"sy": [0.97, 0.99][f]}}   # lùi = lên trên (không lòi đáy)
    if d == "up":
        b["tail"] = {"r": [6, 3][f]}
    return {"bones": b}


_DIE_Y = [0, 1, 4, 8, 11, 11]


def die(f, n, role):
    d = role["dir"]
    k = [0, 0.15, 0.45, 0.8, 1, 1][f]
    if d == "side":
        return {"bones": {"body": {"y": _DIE_Y[f], "r": [0, 1, 3, 4, 3, 3][f]},
                          "head": {"r": 35 * k, "y": 3 * k}, "tail": {"r": -20 * k},
                          "front_n": {"r": -70 * k, "y": -2 * k}, "front_f": {"r": -60 * k, "y": -2 * k},
                          "hind_n": {"r": 55 * k, "y": -2 * k}, "hind_f": {"r": 50 * k, "y": -2 * k}}}
    legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
    b = {"body": {"y": _DIE_Y[f] * (1 if d == "down" else 0.35), "sx": 1 + 0.05 * k}, "head": {"y": 4 * k if d == "down" else 2 * k}}
    for lg in legs:
        b[lg] = {"sy": 1 - 0.45 * k, "y": -1 * k}
    if d == "up":
        b["tail"] = {"r": 15 * k}
    return {"bones": b}


_REAR = [-6, -14, -10, 0, 0, 0, 0, 0]            # side: chồm lên (xoay quanh yên, đầu ngẩng)
_RUSH = [0, 0, 3, 7, 10, 12, 12, 4]              # phi tới (1x px)


def skill(f, n, role):
    d = role["dir"]
    if f >= 2:   # phi nước đại: dùng nhịp walk biên độ lớn
        w = MC.walk((f - 2) % 6, 6, role)
        b = w["bones"]
    else:
        b = {}
    if d == "side":
        b["root"] = {"x": _RUSH[f]}
        b["body"] = {"r": _REAR[f] + (b.get("body", {}).get("r", 0) if f >= 2 else 0)}
        if f < 2:
            b["front_n"] = {"r": -[30, 55][f], "y": -[3, 6][f]}
            b["front_f"] = {"r": -[25, 50][f], "y": -[3, 6][f]}
            b["head"] = {"r": -[6, 12][f]}
            b["tail"] = {"r": [10, 18][f]}
        else:
            for lg in ("hind_n", "hind_f", "front_n", "front_f"):
                if lg in b:
                    b[lg]["r"] = b[lg]["r"] * 1.5
            b["head"] = {"r": 8 + b.get("head", {}).get("r", 0)}
            b["tail"] = {"r": 15 + b.get("tail", {}).get("r", 0)}
        return {"bones": b}
    o = _o(d)
    b["root"] = {"y": (0 if o > 0 else -_RUSH[f] * 0.6) - ([2, 4][f] if f < 2 else 0)}   # down: phi tại chỗ (lao về phía camera sẽ lòi đáy)
    if f < 2:
        legs = ("front_l", "front_r") if d == "down" else ("hind_l", "hind_r")
        for lg in legs:
            b[lg] = {"y": -[2, 4][f], "sy": 1 - 0.1 * (f + 1)}
    return {"bones": b}


ANIM_LIST = {"idle": MC.ANIM_LIST["idle"], "walk": MC.ANIM_LIST["walk"], "attack": (6, 12, False, attack),
             "hurt": (2, 10, False, hurt), "die": (6, 10, False, die), "skill": (8, 12, False, skill)}
ANIMS = {d: ANIM_LIST for d in DIRS}


def _get(fn, f, n, d):
    return fn(f, n, {"dir": d, "legs": ()})["bones"]


def HR_SADDLE(d, anim, f):
    """(dx, dy, góc) của điểm yên ở 1x so với tư thế nghỉ, tính lại từ CHÍNH hàm animation (root + body x/y, body r)."""
    nf, fps, loop, fn = ANIM_LIST[anim]
    b = _get(fn, f, nf, d)
    r, bo = b.get("root", {}), b.get("body", {})
    assert not r.get("r"), "root không được xoay (yên phải tính được)"
    return (r.get("x", 0) + bo.get("x", 0), r.get("y", 0) + bo.get("y", 0), bo.get("r", 0))
