"""
Animation đòn đánh dùng chung cho quái người (H) nhánh quai_v3 — chép + tham số hoá từ GĐ1:
  thrust = đâm giáo (art/rig/specs/mon_khan_vang.py) · chop = bổ rìu (mon_son_tac.py) · shoot = bắn nỏ (mới)
  die_ = die chung + sửa tay/vũ khí nằm dọc thân (như GĐ1 sau duyệt).
role thêm: "tilt" (góc vũ khí sẵn ở hướng ngang), "dtilt" (góc sẵn ở down/up).
Hàm skill (tinh anh, 8 frame) cũng ở đây.
"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[3]          # art/
sys.path.insert(0, str(A / "rig"))
from anims_common import _slide, die, hurt, idle, walk  # noqa: E402,F401


def _n(a):
    return (a + 180) % 360 - 180


def thrust(f, n, role):
    T, DT = role.get("tilt", 0), role.get("dtilt", 0)
    if role["dir"] == "side":
        arm = [0, 30, 45, -25, -40, -15][f]
        world = [T, 70, 80, 90, 90, 60][f]
        slide = [0, 0, 0, 14, 22, 8][f] * role.get("slide", 1)
        loc = _n(world - arm - T)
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
        arm = [0, 25, 35, -20, -50, -20][f]
        world = [DT, -15, -25, 120, 125, 80][f]
        fs = [1, 1, 1, 0.8, 0.75, 1][f]
        slide = [0, 6, 10, 12, -2, 6][f] * role.get("slide", 1)
        z = {"weapon": [2, 2, 2, 8, 8, 8][f], role["hold"]: [3, 3, 3, 9, 9, 9][f]}
    else:
        arm = [0, 15, 25, -15, -30, -10][f]
        world = [DT, 10, 15, -30, -38, -20][f]
        fs = [1, 1, 1, 0.9, 0.85, 0.95][f]
        slide = [0, 0, 0, -8, -14, -4][f] * role.get("slide", 1)
        z = {"weapon": [2, 2, 2, 2, 2, 2][f]}
    loc = _n(world - arm - DT)
    b = {"body": {"r": [0, -3, -5, 3, 6, 2][f] * o, "sy": [1, 1.01, 1.02, 0.98, 0.95, 1][f],
                  "y": [0, -0.5, -1, 0, 1, 0][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": loc * o, "sy": fs, **_slide(slide, loc * o)},
         role["other"]: {"r": [0, 8, 12, -5, -12, 0][f] * -o},
         "head": {"r": [0, -2, -3, 2, 4, 1][f] * o}}
    return {"bones": b, "z": z}


def chop(f, n, role):
    T, DT = role.get("tilt", 0), role.get("dtilt", 0)
    if role["dir"] == "side":
        arm = [0, 110, 165, 50, -60, -25][f]
        world = [T, -20, -60, 60, 135, 80][f]
        b = {"body": {"r": [0, -5, -8, 4, 9, 3][f], "x": [0, -1, -2, 1, 2, 0.5][f],
                      "sy": [1, 1.01, 1.02, 0.99, 0.96, 1][f]},
             "head": {"r": [0, -3, -5, 2, 5, 1][f]},
             "arm_n": {"r": arm}, "weapon": {"r": _n(world - arm - T)},
             "arm_f": {"r": [0, 25, 35, -10, -35, -15][f]},
             role["legs"][0]: {"r": [0, 5, 8, -12, -18, -8][f]},
             role["legs"][1]: {"r": [0, -4, -6, 10, 14, 6][f]}}
        z = {"weapon": [role.get("wz", 5), 1, 1, 9, 9, 9][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    arm = [0, 110, 160, 70, -60, -20][f]
    world = [DT, 50, -10, 110, 130, 100][f]
    fs = [1, 1, 1, 0.95, 0.9, 0.95][f]
    b = {"body": {"r": [0, -3, -5, 3, 6, 2][f] * o, "sy": [1, 1.01, 1.03, 0.99, 0.95, 1][f],
                  "y": [0, -0.5, -1, 0, 1, 0][f]},
         role["hold"]: {"r": arm * o}, "weapon": {"r": _n(world - arm - DT) * o, "sy": fs},
         role["other"]: {"r": [0, 10, 15, 5, -10, 0][f] * -o},
         "head": {"r": [0, -2, -3, 2, 4, 1][f] * o}}
    if role["dir"] == "down":
        z = {"weapon": [2, 2, 2, 8, 8, 8][f], role["hold"]: [3, 3, 3, 9, 9, 9][f]}
    else:
        z = {"weapon": [2, 2, 2, 1, 1, 1][f]}
    return {"bones": b, "z": z}


def shoot(f, n, role):
    """Bắn nỏ: 0 thủ · 1 nâng nỏ · 2 ngắm (giữ) · 3 bóp lẫy · 4 BẮN (giật lùi, frame trúng) · 5 hạ.
    Nỏ cầm tay hold; tay kia đỡ báng."""
    T, DT = role.get("tilt", 0), role.get("dtilt", 0)
    if role["dir"] == "side":
        arm = [0, -55, -75, -75, -68, -30][f]          # âm = đưa ra trước (ngang ngực)
        world = [T, 60, 90, 90, 84, 50][f]             # 90 = nỏ chĩa thẳng tới trước
        slide = [0, 6, 10, 10, 14, 4][f]
        loc = _n(world - arm - T)
        b = {"body": {"r": [0, 1, 2, 2, -3, 0][f], "x": [0, 0, 0.5, 0.5, -2, 0][f]},
             "head": {"r": [0, 2, 4, 4, 0, 1][f]},
             "arm_n": {"r": arm}, "weapon": {"r": loc, **_slide(slide, loc)},
             "arm_f": {"r": [0, -45, -65, -65, -58, -25][f]},
             role["legs"][0]: {"r": [0, -4, -6, -6, -2, 0][f]},
             role["legs"][1]: {"r": [0, 4, 6, 6, 3, 0][f]}}
        z = {"weapon": [7, 9, 9, 9, 9, 9][f], "arm_n": [6, 10, 10, 10, 10, 10][f]}
        return {"bones": b, "z": z}
    o = role["out"]
    if role["dir"] == "down":
        arm = [0, -15, -25, -25, -22, -8][f]           # tay đưa ra trước về phía camera -> ngắn lại (asy)
        world = [DT, -70, -135, -135, -130, -45][f]     # nỏ chĩa chéo xuống trước (về phía camera), rút ngắn
        fs = [1, 0.8, 0.7, 0.7, 0.74, 0.9][f]
        asy = [1, 0.85, 0.72, 0.72, 0.76, 0.92][f]
        z = {"weapon": [2, 8, 8, 8, 8, 8][f], role["hold"]: [3, 9, 9, 9, 9, 9][f]}
    else:
        arm = [0, -25, -40, -40, -35, -12][f]
        world = [DT, 0, 0, 0, 3, 0][f]
        fs = [1, 0.9, 0.75, 0.75, 0.8, 0.95][f]
        asy = [1, 0.85, 0.7, 0.7, 0.72, 0.92][f]
        z = {"weapon": [2, 2, 2, 2, 2, 2][f]}
    loc = _n(world - arm - DT)
    b = {"body": {"y": [0, -0.5, -1, -1, 0.5, 0][f], "sy": [1, 1.01, 1.01, 1.01, 0.98, 1][f]},
         role["hold"]: {"r": arm * o, "sy": asy}, "weapon": {"r": loc * o, "sy": fs},
         role["other"]: {"r": [0, -20, -30, -30, -26, -8][f] * -o, "sy": asy},
         "head": {"r": [0, 0, 1, 1, -2, 0][f] * o}}
    return {"bones": b, "z": z}


def die_(f, n, role):
    fr = die(f, n, role)
    T = role.get("tilt", 0)
    if role["dir"] == "side":
        arm = [0, 20, 30, 25, 10, 10][f]
        drop = [0, 0.3, 0.6, 0.9, 1, 1][f]
        fr["bones"]["arm_n"] = {"r": arm}
        fr["bones"]["weapon"] = {"r": drop * (-arm - T)}
    else:
        o = role["out"]
        k = [0, 0.3, 0.6, 0.9, 1, 1][f]
        fr["bones"][role["hold"]] = {"r": (1 - k) * fr["bones"][role["hold"]]["r"] + k * 6 * o}
        fr["bones"]["weapon"] = {"r": -k * 6 * o}
    return fr


def anim_list(attack):
    return {
        "idle": (4, 10, True, idle),
        "walk": (6, 10, True, walk),
        "attack": (6, 12, False, attack),
        "hurt": (2, 10, False, hurt),
        "die": (6, 10, False, die_),
    }
