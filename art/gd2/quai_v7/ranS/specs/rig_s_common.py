"""
Rig S (rắn / giao long) — phần dùng chung. Spec con chỉ cần: ảnh gốc 3 hướng + điểm sống lưng + đa giác đầu.

Cấu trúc xương (dựng tự động từ điểm sống lưng pts[0] = chóp đuôi ... pts[-1] = khớp đầu):
  root (gốc chân, pivot) > body (đốt gốc, chỉ số `root_seg`)
    > t1 > t2 > ... (đốt phía đuôi, xoay quanh khớp phía thân)
    > n1 > n2 > ... > head (> tongue)  (đốt phía cổ, xoay quanh khớp phía thân)
Mỗi đốt là 1 bộ phận cắt tự động (Voronoi theo sống lưng, xem tools/rig_build_s.py), có `overlap` chép
thêm điểm ảnh gốc của đốt cha quanh khớp, đặt DƯỚI đốt cha (z giảm dần từ thân ra hai đầu) -> uốn không hở.
Đầu (và lưỡi nếu có) là đa giác riêng, z trên cùng.

Animation viết theo danh sách xương trong role ("tails", "necks"), nên dùng được cho mọi số đốt.
Góc dương = chiều kim đồng hồ (Godot, y xuống). Đơn vị px ở 1x.
"""

import math

K = 0.13          # px 1x trên 1 px ảnh gốc — dùng CHUNG cho 3 hướng để cùng cỡ (spec con có thể đổi)


def make_dir(src, pts, root_seg, head_poly, feet_x, bbox_h, *, dname, k=K, ov_r=38,
             tongue_poly=None, tongue_root=None, neck_z=0, fills=None, extra=None):
    """Dựng dict hướng cho rig_build_s. bbox_h: chiều cao vật trong ảnh gốc (để mọi hướng cùng tỉ lệ k)."""
    n = len(pts) - 1                      # số đốt
    R = root_seg
    seg_bone, bones, parts = {}, {}, []
    lo = max(p[1] for p in pts)
    bones["root"] = (None, (feet_x, lo))
    for i in range(n):
        if i == R:
            seg_bone[i] = "body"
        elif i < R:
            seg_bone[i] = f"t{R - i}"
        else:
            seg_bone[i] = f"n{i - R}"
    mid = ((pts[R][0] + pts[R + 1][0]) / 2, (pts[R][1] + pts[R + 1][1]) / 2)
    bones["body"] = ("root", mid)
    for i in range(R - 1, -1, -1):        # phía đuôi: khớp = pts[i+1], cha = đốt i+1
        bones[seg_bone[i]] = (seg_bone[i + 1], pts[i + 1])
    for i in range(R + 1, n):             # phía cổ: khớp = pts[i], cha = đốt i-1
        bones[seg_bone[i]] = (seg_bone[i - 1], pts[i])
    last = seg_bone[n - 1]
    bones["head"] = (last, pts[n])
    tails = [seg_bone[i] for i in range(R - 1, -1, -1)]
    necks = [seg_bone[i] for i in range(R + 1, n)]

    parts.append({"name": "head", "bone": "head", "z": 40, "cut_outline": False, "poly": head_poly,
                  "overlap": {"center": pts[n], "r": ov_r * 0.8, "from": [last]}})
    if tongue_poly:
        bones["tongue"] = ("head", tongue_root)
        parts.append({"name": "tongue", "bone": "tongue", "z": 39, "cut_outline": False, "poly": tongue_poly})
    for i in range(n):
        b = seg_bone[i]
        p = {"name": b, "bone": b, "cut_outline": False, "poly": None}
        if i == R:
            p["z"] = 20
        elif i < R:
            p["z"] = 20 - (R - i)
            p["overlap"] = {"center": pts[i + 1], "r": ov_r, "from": [seg_bone[i + 1]]}
        else:
            p["z"] = 20 - (i - R) + neck_z
            p["overlap"] = {"center": pts[i], "r": ov_r, "from": [seg_bone[i - 1]]}
        if fills and b in fills:
            p["fills"] = fills[b]
        parts.append(p)
    D = {"src": src, "feet_x": feet_x, "height_px": k * bbox_h + 4,
         "bones": bones, "parts": parts,
         "chain": {"pts": pts, "parts": [seg_bone[i] for i in range(n)]},
         "role": {"dir": dname, "legs": (), "tails": tails, "necks": necks, "tongue": bool(tongue_poly)}}
    if extra:
        D.update(extra)
    return D


# ---------------- animation ----------------

def _tongue(b, role, show):
    v = {}
    if role.get("tongue"):
        v["tongue"] = bool(show)
    return v


def idle(f, n, role):
    d = role["dir"]
    ph = 2 * math.pi * f / n
    b = {"body": {"sy": 1 - 0.015 * (1 - math.cos(ph)), "sx": 1 + 0.008 * (1 - math.cos(ph))}}
    T, N = role["tails"], role["necks"]
    for i, t in enumerate(T):
        amp = (1.5 + 1.5 * i) if d == "side" else 0.8      # trước/sau: thân cuộn, nhiều khớp -> góc nhỏ đều
        b[t] = {"r": amp * math.sin(ph - 0.8 * i)}
    for i, nb in enumerate(N):
        b[nb] = {"r": (1.5 if d == "side" else 1.0) * math.sin(ph + 0.6 * i) * (1 if i % 2 == 0 else -1)}
    b["head"] = {"y": 0.6 * math.sin(ph), "r": -1.0 * math.sin(ph) if d == "side" else 0}
    return {"bones": b, "vis": _tongue(b, role, f in (1, 2))}


def walk(f, n, role):
    """Trườn lượn sóng: sóng chạy từ cổ về chóp đuôi (mỗi khớp trễ pha), thân nhún nhẹ, đầu giữ ổn định."""
    d = role["dir"]
    ph = 2 * math.pi * f / n
    T, N = role["tails"], role["necks"]
    A = 9 if d == "side" else 7
    b = {"body": {"r": 2.0 * math.sin(ph), "y": -0.6 * abs(math.sin(ph))}}
    for i, t in enumerate(T):
        amp = A * (0.8 + 0.25 * i) if d == "side" else 2.2
        b[t] = {"r": amp * math.sin(ph - 1.1 * (i + 1))}
    # cổ: đốt gần thân lượn theo, đốt trên bù lại để đầu không lắc nhiều
    acc = 2.0 * math.sin(ph)
    for i, nb in enumerate(N):
        r = (A * 0.5 * math.sin(ph + 1.1 * (i + 1))) if i < len(N) - 1 else 0
        if i == len(N) - 1:
            r = -acc                       # đốt cuối bù tổng góc -> đầu gần như thẳng
        b[nb] = {"r": r}
        acc += r
    b["head"] = {"r": -0.3 * acc, "y": 0.4 * math.sin(2 * ph)}
    if d != "side":
        b["root"] = {"x": 0.8 * math.sin(ph)}
    return {"bones": b, "vis": _tongue(b, role, f in (2, 3))}


def attack(f, n, role):
    """Ngóc đầu mổ: rụt cổ lấy đà (1, 2) -> mổ (3 = TRÚNG, 12 fps) -> thu về (4, 5)."""
    d = role["dir"]
    N = role["necks"]
    b = {}
    if d == "side":
        n1 = [0, -8, -14, 12, 6, 1][f]
        n2 = [0, -6, -10, 20, 10, 2][f]
        n3 = [0, -4, -6, 14, 7, 1][f]
        hd = [0, -4, -6, -30, -16, -3][f]
        rots = [n1, n2, n3] + [0] * 8
        for i, nb in enumerate(N):
            b[nb] = {"r": rots[i] if i < 3 else 0}
        b["head"] = {"r": hd}
        b["root"] = {"x": [0, -2, -3, 6, 3, 1][f], "y": [0, 0, 0, -1.5, -0.5, 0][f]}   # mổ: đầu chúi sát đất, không lún
        b["body"] = {"sx": [1, 0.97, 0.95, 1.05, 1.02, 1][f]}
        for i, t in enumerate(role["tails"]):
            b[t] = {"r": [0, 3, 5, -4, -2, 0][f]}
    else:
        o = 1 if d == "down" else -1      # down: mổ về phía người xem (xuống, to ra); up: ra xa (lên, nhỏ lại)
        sc = [1, 0.97, 0.95, 1.12, 1.06, 1.01][f] if d == "down" else [1, 1.02, 1.03, 0.92, 0.96, 1][f]
        # cổ vươn đều: mỗi đốt cổ dời 1 phần (cộng dồn theo cây xương), khe mỗi khớp < bán kính overlap
        step = [0, -1, -1.5, 2.2, 1.1, 0.3][f]
        for nb in N:
            b[nb] = {"y": o * step}
        b["head"] = {"y": o * step, "sx": sc, "sy": sc}
        b["root"] = {"y": o * [0, -1, -1.5, 2, 1, 0][f]}
        b["body"] = {"sy": [1, 0.98, 0.97, 1.03, 1.01, 1][f]}
    return {"bones": b, "vis": _tongue(b, role, f in (3, 4))}


def hurt(f, n, role):
    d = role["dir"]
    N = role["necks"]
    b = {"body": {"sy": [0.93, 0.97][f], "sx": [1.04, 1.02][f]}}
    if d == "side":
        b["root"] = {"x": [-4, -1.5][f]}
        for i, nb in enumerate(N[:3]):
            b[nb] = {"r": [[-10, -6, -4][i], [-4, -2, -1][i]][f]}
        b["head"] = {"r": [-10, -4][f]}
    else:
        o = 1 if d == "down" else -1
        b["root"] = {"y": -o * [3, 1][f]}
        b["head"] = {"y": -o * [2.5, 1][f], "r": [6, 2][f]}
    for i, t in enumerate(role["tails"]):
        b[t] = {"r": [-4, -1.5][f] if d == "side" else [-0.8, -0.3][f]}
    return {"bones": b, "vis": _tongue(b, role, False)}


def die(f, n, role):
    """Cổ đổ gục xuống đất, đầu nằm nghiêng, đuôi duỗi giật rồi nằm im (giữ frame cuối)."""
    d = role["dir"]
    N = role["necks"]
    k = [0, 0.2, 0.5, 0.8, 1, 1][f]
    b = {"body": {"sy": 1 - 0.08 * k}}
    if d == "side":
        rots = role.get("die_side", [6, 27, 15, 5])
        for i, nb in enumerate(N):
            b[nb] = {"r": (rots[i] if i < len(rots) else 0) * k}
        b["head"] = {"r": role.get("die_head", 0) * k}
    else:
        # trước/sau: cổ sụp xuống (mỗi đốt cổ trượt xuống dưới đốt cha), đầu ngả nghiêng nằm sát đất
        drop = role.get("die_drop", 4.0)
        for nb in N:
            b[nb] = {"y": drop * k}
        b["head"] = {"y": drop * 0.6 * k, "r": role.get("die_head_front", 65) * k}
    tw = [0, 4, -3, 2, 0, 0][f] if d == "side" else [0, 1.5, -1, 0.5, 0, 0][f]
    for i, t in enumerate(role["tails"]):
        b[t] = {"r": tw}
    return {"bones": b, "vis": _tongue(b, role, False)}


ANIM_LIST = {
    "idle": (4, 8, True, idle),
    "walk": (6, 10, True, walk),
    "attack": (6, 12, False, attack),
    "hurt": (2, 10, False, hurt),
    "die": (6, 10, False, die),
}
