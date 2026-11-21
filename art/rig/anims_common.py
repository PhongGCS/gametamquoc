"""
art/rig/anims_common.py — animation dùng chung cho mọi hero người chơi (idle, walk, hurt, die, gather,
ride_idle, ride_walk). attack và cast khác theo vũ khí, nằm trong spec từng hero.

Mỗi hàm: (frame, số frame, role) -> {"bones": {bone: {r,x,y,sx,sy}}, "z": {...}, "vis": {...}}
Đơn vị: px ở 1x và độ. Góc dương = chiều kim đồng hồ (Godot, trục y hướng xuống).
role: dir (down|up|side), hold (tay cầm vũ khí), other, out (+1/-1: dấu của "vung ra ngoài"
cho tay cầm), legs (chân 1, chân 2), tilt (độ nghiêng sẵn của vũ khí ở hướng ngang).
"""

import math

def _slide(d, wpn_local_deg):
    """Dịch điểm cầm dọc cán vũ khí (d px 1x, dương = cầm ngắn lại, lưỡi lùi về phía tay)."""
    a = math.radians(wpn_local_deg)
    return {"x": -d * math.sin(a), "y": d * math.cos(a)}


def _arms(role, hold_r, other_r):
    """hold_r/other_r: góc 'ra ngoài' (dương = vung ra xa thân) -> góc thật theo hướng."""
    o = role["out"]
    return {role["hold"]: {"r": hold_r * o}, role["other"]: {"r": -other_r * o}}


def idle(f, n, role):
    bob = [0, -1, -2, -1][f]
    b = {"body": {"y": bob}, "head": {"y": [0, 0, -0.5, 0][f]}}
    sw = [0, 1.5, 2.5, 1.5][f]
    b.update(_arms(role, sw, sw))
    return {"bones": b}


def walk(f, n, role):
    ph = 2 * math.pi * f / n
    bob = -3.5 * abs(math.sin(ph))
    b = {"body": {"y": bob, "r": 2 * math.sin(ph)}, "head": {"y": 0.5 * math.sin(ph)}}
    l1, l2 = role["legs"]
    if role["dir"] == "side":
        b[l1] = {"r": -20 * math.sin(ph)}
        b[l2] = {"r": 20 * math.sin(ph)}
        b[role["hold"]] = {"r": 18 * math.sin(ph)}
        b[role["other"]] = {"r": -18 * math.sin(ph)}
    else:
        # Xuống / lên: chân nhấc luân phiên rõ (nâng 7 px + co ngắn), thân nhún 3.5 px, xoay thân ≤ 1.5°.
        # Tay đánh NGƯỢC chân: chân trái (màn hình) nhấc -> tay phải vung ra trước, tay trái lùi về sau.
        s = math.sin(ph)
        fl, fr = max(0.0, s), max(0.0, -s)            # độ nhấc chân trái / phải
        b["body"]["r"] = 1.5 * s
        b["head"] = {"y": 0.3 * s}
        b["leg_l"] = {"y": -7 * fl, "sy": 1 - 0.14 * fl}
        b["leg_r"] = {"y": -7 * fr, "sy": 1 - 0.14 * fr}
        # vung ra trước: tay xoè ra + hạ xuống; lùi về sau: tay khép vào + nâng lên, ngắn lại
        b["arm_l"] = {"r": 12 * fr - 6 * fl, "y": 1.0 * fr - 1.5 * fl, "sy": 1 - 0.08 * fl}
        b["arm_r"] = {"r": -(12 * fl - 6 * fr), "y": 1.0 * fl - 1.5 * fr, "sy": 1 - 0.08 * fr}
        # vũ khí bù lại một phần góc tay để vẫn gần thẳng đứng (đao dài không quét lung tung)
        b["weapon"] = {"r": -0.6 * b[role["hold"]]["r"]}
    return {"bones": b}


def hurt(f, n, role):
    o = role["out"]
    if role["dir"] == "side":
        b = {"body": {"r": [-10, -5][f], "x": [-2, -1][f], "sy": [0.94, 0.98][f]},
             "head": {"r": [-8, -3][f]}, "arm_n": {"r": [25, 12][f]}, "arm_f": {"r": [20, 10][f]}}
        return {"bones": b}
    b = {"body": {"y": [-1.5, -0.5][f], "sx": [1.05, 1.02][f], "sy": [0.92, 0.97][f]},
         "head": {"r": [6 * o, 3 * o][f], "y": [-1, 0][f]}}
    b.update(_arms(role, [22, 10][f], [22, 10][f]))
    return {"bones": b}


def die(f, n, role):
    # loạng choạng → ngã ra sau → nằm (giữ frame cuối). Nằm ngang trong ô, không tràn mép.
    # ngã về phía tay KHÔNG cầm vũ khí để đao không văng ra khỏi ô
    if role["dir"] == "side":
        r = [0, -8, -25, -55, -88, -90][f]
        x = [0, 2, 12, 30, 46, 46][f]
    else:
        o = role["out"]
        r = [0, -6 * o, 20 * o, 55 * o, 86 * o, 90 * o][f]
        x = [0, 1 * o, -10 * o, -28 * o, -46 * o, -46 * o][f]
    lift = role.get("die_lift", 24)   # nhấc người nằm lên để thân không tràn đáy ô
    b = {"root": {"r": r, "x": x, "y": [0, 0, -lift / 6, -lift / 2, -lift, -lift][f],
                  "sy": [1, 1, 1, 1, 0.94, 1][f]}}
    # đao rơi khỏi tay dần, cuối cùng nằm song song mặt đất (không thò xuống dưới ô)
    drop = [0, 0.3, 0.6, 0.9, 1, 1][f]
    if role["dir"] == "side":
        arm = [0, 20, 40, 60, 70, 70][f]
        b["arm_n"] = {"r": arm}
        b["arm_f"] = {"r": [0, 15, 30, 45, 55, 55][f]}
        b[role["legs"][0]] = {"r": [0, -10, -20, -25, -20, -20][f]}
        b["weapon"] = {"r": drop * (-arm - role.get('tilt', 0))}
    else:
        o = role["out"]
        arm = [0, 20, 35, 45, 50, 50][f]
        b.update(_arms(role, arm, [0, 10, -5, -20, -30, -30][f]))   # tay kia gập vào sát thân khi nằm
        # tay cầm buông dần xuôi dọc thân, vũ khí song song thân -> khi ngã nằm dọc theo người
        # (trước đây tay giơ ra 50° nên đao / giáo chĩa lên trời như vẫn còn cầm — sửa 2026-11-05)
        b[role["hold"]] = {"r": ((1 - drop) * arm + drop * 6) * o}
        b["weapon"] = {"r": -drop * 6 * o}
    return {"bones": b}


def gather(f, n, role):
    # cuốc: giơ lên (0-1) → bổ xuống (2 = chạm đất) → nhấc lên (3). Đao cất, hiện cuốc.
    vis = {"weapon": False, "tool": True}
    if role["dir"] == "side":
        arm = [-120, -160, -40, -90][f]
        k = role.get("gather_dip", 0)   # độ chúi thêm của đầu cuốc khi bổ (để không vươn ra khỏi ô)
        tool = [100, 150, 140 + k, 120 + role.get("gather_lift3", 0)][f]
        b = {"arm_n": {"r": arm}, "tool": {"r": tool}, "arm_f": {"r": [-60, -80, -20, -45][f]},
             "body": {"r": [-3, -5, 6, 2][f], "y": [-1, -2, 1, 0][f]}}
        return {"bones": b, "vis": vis}
    o = role["out"]
    arm = [90, 150, 20, 45][f]
    tool = [-60, -170, 140, 60][f]
    b = {role["hold"]: {"r": arm * o}, "tool": {"r": tool * o},
         role["other"]: {"r": -[50, 100, 15, 30][f] * o},
         "body": {"y": [-1, -2, 1, 0][f], "sy": [1.01, 1.03, 0.95, 1][f]}}
    return {"bones": b, "vis": vis, "z": {"tool": 8, role["hold"]: 9}}


SADDLE = (64, 106)   # điểm hông khi cưỡi, toạ độ trong ô 128 — trùng điểm yên của mọi con ngựa


def _ride(f, n, role, bob, sway):
    # Dời cả người để hông về đúng SADDLE (giống nhau cho mọi hero, mọi hướng).
    # Chân đứng ẩn, thay bằng cặp chân ngồi vẽ sẵn (đùi dạng, gối gập) "r<tên chân>", gắn ở hông nên
    # đứng yên trên yên ngựa; chỉ thân / đầu / tay nhún theo nước ngựa.
    # Lớp trang bị v2 (rig_build: D["ride"]): chân ngồi gắn xương hông riêng (role["ride_bones"], đặt ở hông thật của
    # thân trọc v2 thay vì xương chân rig gốc nằm ngang gối v2) và vài bộ phận đổi sang bản cắt ngang hông
    # (role["ride_vis"]: thân trọc / quần bỏ phần ống đứng dưới hông). Hero gốc không có 2 khoá này → như cũ.
    hx, hy = role.get("hip_cell", SADDLE)
    b = {"root": {"x": SADDLE[0] - hx, "y": SADDLE[1] - hy},
         "body": {"y": bob[f]}, "head": {"y": 0.3 * bob[f]}}
    l1, l2 = role["legs"]
    rb = role.get("ride_bones", {})
    vis = {l1: False, l2: False, "r" + l1: True, "r" + l2: True}
    vis.update(role.get("ride_vis", {}))
    l1, l2 = rb.get(l1, l1), rb.get(l2, l2)
    if role["dir"] == "side":
        b[l1] = {"r": 0.5 * sway[f]}
        b[l2] = {"r": 0.5 * sway[f]}
        b["arm_n"] = {"r": -35 + sway[f]}
        b["arm_f"] = {"r": -30 + sway[f]}
        b["weapon"] = {"r": 35}
    else:
        b[l1] = {"r": 0.4 * sway[f]}
        b[l2] = {"r": -0.4 * sway[f]}
        b.update(_arms(role, -12 + sway[f], -12 + sway[f]))
        b["weapon"] = {"y": -9}          # nhấc vũ khí: người ngồi thấp xuống, đốc đao không chạm đáy ô
    return {"bones": b, "vis": vis}


def ride_idle(f, n, role):
    return _ride(f, n, role, [0, -0.5, -1, -0.5], [0, 1, 2, 1])


def ride_walk(f, n, role):
    return _ride(f, n, role, [0, -2.5, -4, -1, -2.5, -4], [0, 3, 5, 0, 3, 5])


def anim_list(attack, cast):
    """Thứ tự hàng đúng YEU_CAU_SPRITE §1 (khớp HERO_ROWS trong client/scripts/sprite_sheet.gd)."""
    return {
        "idle": (4, 10, True, idle),
        "walk": (6, 10, True, walk),
        "attack": (6, 12, False, attack),
        "cast": (6, 12, False, cast),
        "hurt": (2, 10, False, hurt),
        "die": (6, 10, False, die),
        "gather": (4, 10, True, gather),
        "ride_idle": (4, 10, True, ride_idle),
        "ride_walk": (6, 10, True, ride_walk),
    }
