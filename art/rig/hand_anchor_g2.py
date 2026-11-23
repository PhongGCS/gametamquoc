"""
rig/hand_anchor_g2.py — điểm cầm vũ khí + vùng bàn tay cầm của thân v2 (hand_anchor.json classes.g2_nam / g2_nu).

  uv run --with pillow --with numpy python3 art/rig/hand_anchor_g2.py [--check]

Đọc rigdata Godot của thân trọc v2 (art/rig/godot/rigdata_g2_body_<giới>_<hướng>.json, bake từ specs/g2/g2_body_<giới>.py:
rig hero_chien_nam + xương / đa giác tay make_spec.ARM_FIX) và tính bằng đúng phép FK của gear/tools/hand_anchor.py
(global = parent · T · R · S, gốc = feet4; ô 1x = ô 4x / 4). Ghi vào client/assets/sprites/hand_anchor.json:

1. side, các khung rig hero_chien_nam TRƯỢT điểm cầm (vệt "position" của xương weapon khác vị trí nghỉ — đòn chém
   nghiêng attack khung 3–5, anims_common._slide 14 / 22 / 12 px "cầm ngắn lại" cho thanh quan đao dài của rig gốc):
   điểm cầm rơi về cẳng tay / vai (cách tâm bàn tay 6–18 px, phía khuỷu tay), mọi vũ khí v2 như mọc ra từ cẳng tay.
   Khung đó tính lại x, y, m, rot, sx, sy = xương "weapon" của rig v2 (con của arm_n) ở VỊ TRÍ NGHỈ (bỏ vệt trượt) →
   điểm cầm cách bàn tay đúng như khung đứng. Góc (m / rot) không đổi (vệt xoay của xương giống nhau); visible / z /
   front / over / helm_over_weapon giữ nguyên. Khung khác giữ nguyên bảng cũ (bản sao classes.chien: lệch bàn tay v2
   ≤ 1–7 px vì xương tay rig gốc quay quanh vai x 450, tay v2 quanh x 414 — vẫn nằm ở bàn tay; các hằng số chống che
   mặt của gear_draw.gd như SIDE_CAST / THRUST_SLIDE đã chỉnh theo bảng này). down / up giữ nguyên.
2. Mọi hướng: "hand" = đa giác lồi (toạ độ ô 1x, [x0, y0, x1, y1, …]) bao bàn tay cầm vũ khí (dải dưới cùng H_HAND px
   ảnh nguồn của đa giác tay cầm ARM_FIX — side arm_n, down arm_l, up arm_r = cha của xương weapon), nới HAND_PAD px,
   đặt theo FK của xương tay ở khung đó. Chỉ ghi ở khung rig vẽ tay cầm ĐÈ lên vũ khí (tên tay cầm có trong "over"):
   gear_draw.gd vẽ lại thân + lớp đồ trong đa giác này SAU vũ khí → nắm tay ôm lấy cán / báng / chuôi cung.

--check: in khoảng cách điểm cầm → tâm bàn tay (FK điểm ảnh bàn tay) từng khung, trước / sau.
"""
import json
import math
import sys
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True          # không ghi lại __pycache__ (anims_common.cpython-312.pyc có trong git)
RIG = Path(__file__).resolve().parent
sys.path.insert(0, str(RIG))
ANCHOR = RIG.parents[1] / "client/assets/sprites/hand_anchor.json"
ROWS = ["idle", "walk", "attack", "cast", "hurt", "die", "gather", "ride_idle", "ride_walk"]
DIRS = ("down", "side", "up")
SIDE_BAKE_ROT = -40     # = specs/hero_chien_nam.py SIDE_TILT (bake_rot của ảnh vũ khí rig gốc) — như hand_anchor.py
H_HAND = 105            # px ảnh nguồn: bàn tay = dải dưới cùng của đa giác tay (cổ tay → đầu ngón)
HAND_PAD = 10           # px ảnh nguồn: nới đa giác ra ngoài nét viền tay (~0,9 px ô 1x)
HAND_VERTS = 10         # số đỉnh tối đa của đa giác lồi


def mat(pos, rot, scl):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([[c * scl[0], -s * scl[1], pos[0]], [s * scl[0], c * scl[1], pos[1]], [0, 0, 1]])


def load_spec(gender):
    sp = importlib.util.spec_from_file_location(f"g2_body_{gender}", RIG / f"specs/g2/g2_body_{gender}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def fk(rd, f, an, noslide=False, rest_pose=False):
    parent = {b: p for b, p, _ in rd["bones"]}
    rest = {b: tuple(pos) for b, _, pos in rd["bones"]}
    path = rd["bone_path"]
    tr = {} if rest_pose else rd["anims"][an]["tracks"]
    G = {}

    def glob(b):
        if b in G:
            return G[b]
        p = path[b]
        pos = rest[b] if (noslide and b == "weapon") else tr.get(f"{p}:position", [rest[b]] * (f + 1))[f]
        m = mat(pos, tr.get(f"{p}:rotation", [0] * (f + 1))[f], tr.get(f"{p}:scale", [(1, 1)] * (f + 1))[f])
        base = mat(rd["feet4"], 0, (1, 1)) if parent[b] is None else glob(parent[b])
        G[b] = base @ m
        return G[b]
    for b in path:
        glob(b)
    return G


def hull(pts):
    """bao lồi (Andrew), ngược chiều kim đồng hồ trong hệ y xuống."""
    P = sorted(set(map(tuple, pts)))
    if len(P) < 3:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _cross2(u, v):
    return float(u[0] * v[1] - u[1] * v[0])


def simplify(poly, n):
    """bỏ dần đỉnh có tam giác nhỏ nhất tới còn n đỉnh, rồi nới các cạnh ra ngoài để vẫn trùm đa giác gốc."""
    P = [np.array(p, float) for p in poly]
    orig = np.array(poly, float)
    while len(P) > n:
        areas = [abs(_cross2(P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i - 1])) for i in range(len(P))]
        P.pop(int(np.argmin(areas)))
    # đẩy từng cạnh ra ngoài tới khi mọi đỉnh gốc nằm trong (đa giác lồi), rồi lấy giao các cạnh kề
    c = np.mean(P, 0)
    lines = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        nrm = np.array([b[1] - a[1], a[0] - b[0]])
        nrm /= max(np.hypot(*nrm), 1e-9)
        if (a - c) @ nrm < 0:
            nrm = -nrm
        d = max(float((orig @ nrm).max()), float(a @ nrm))
        lines.append((nrm, d))
    out = []
    for i in range(len(lines)):
        (n1, d1), (n2, d2) = lines[i - 1], lines[i]
        A = np.array([n1, n2])
        out.append(np.linalg.solve(A, [d1, d2]) if abs(np.linalg.det(A)) > 1e-6 else P[i])
    return [tuple(map(float, p)) for p in out]


def hand_poly_src(spec, rd, d):
    """(xương tay cầm, đa giác lồi bàn tay trong toạ độ ảnh nguồn)."""
    hold = {b: p for b, p, _ in rd["bones"]}["weapon"]
    poly, _ = spec.ARM[d][hold]
    src = np.asarray(Image.open(spec.DIRS[d]["src"]).convert("RGBA"))
    m = Image.new("L", (src.shape[1], src.shape[0]), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    m = (np.asarray(m) > 0) & (src[..., 3] > 127)
    ys, xs = np.nonzero(m)
    sel = ys > ys.max() - H_HAND
    pts = np.stack([xs[sel], ys[sel]], 1)
    # nới HAND_PAD: thêm 8 hướng quanh mỗi điểm biên của bao lồi
    hp = np.array(hull(pts), float)
    ring = [hp + HAND_PAD * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    hp = hull(np.round(np.concatenate(ring), 2))
    return hold, simplify(hp, HAND_VERTS), pts


def to_cell(spec, rd, d, hold, pts_src, frame_glob, rest_glob):
    D = spec.DIRS[d]
    s = spec.HEIGHT4 / D["fig_h"]
    P = np.asarray(pts_src, float)
    p4 = np.stack([rd["feet4"][0] + (P[:, 0] - D["feet_x"]) * s, rd["feet4"][1] + (P[:, 1] - D["feet_y"]) * s], 1)
    loc = np.linalg.inv(rest_glob[hold]) @ np.vstack([p4.T, np.ones(len(p4))])
    return ((frame_glob[hold] @ loc)[:2] / 4.0).T


def slid(rd, an, f):
    """khung có vệt trượt điểm cầm (xương weapon lệch khỏi vị trí nghỉ)."""
    rest = {b: pos for b, _, pos in rd["bones"]}["weapon"]
    pos = rd["anims"][an]["tracks"].get(f"{rd['bone_path']['weapon']}:position", [rest] * (f + 1))[f]
    return math.hypot(pos[0] - rest[0], pos[1] - rest[1]) > 0.5


def side_frame(G, fr):
    g = G["weapon"]
    br = math.radians(SIDE_BAKE_ROT)
    Rb = np.array([[math.cos(br), -math.sin(br)], [math.sin(br), math.cos(br)]])
    Lm = g[:2, :2] @ Rb
    th = math.atan2(g[1, 0], g[0, 0])
    sx = math.hypot(g[0, 0], g[1, 0])
    sy = (g[0, 0] * g[1, 1] - g[0, 1] * g[1, 0]) / sx
    out = dict(fr)
    out.update({"x": round(g[0, 2] / 4, 2), "y": round(g[1, 2] / 4, 2),
                "m": [round(float(v), 4) for v in (Lm[0, 0], Lm[0, 1], Lm[1, 0], Lm[1, 1])],
                "rot": round(math.degrees(th) + SIDE_BAKE_ROT, 2), "sx": round(sx, 4), "sy": round(sy, 4)})
    return out


def build(data, check=False):
    for gender in ("nam", "nu"):
        spec = load_spec(gender)
        cls = data["classes"]["g2_" + gender]
        for d in DIRS:
            rd = json.loads((RIG / f"godot/rigdata_g2_body_{gender}_{d}.json").read_text())
            G0 = fk(rd, 0, "idle", rest_pose=True)
            hold, hpoly, hpix = hand_poly_src(spec, rd, d)
            frames = cls["dirs"][d]["frames"]
            for an in ROWS:
                for f, fr in enumerate(frames[an]):
                    Gn = fk(rd, f, an, noslide=True)
                    new = side_frame(Gn, fr) if d == "side" and slid(rd, an, f) else dict(fr)
                    if check:
                        c = to_cell(spec, rd, d, hold, hpix, Gn, G0).mean(0)
                        print(f"{gender} {d:4s} {an:9s} {f}: anchor→hand {math.hypot(fr['x'] - c[0], fr['y'] - c[1]):5.2f}"
                              f" → {math.hypot(new['x'] - c[0], new['y'] - c[1]):5.2f} px")
                    new.pop("hand", None)
                    if hold in fr.get("over", []):
                        q = to_cell(spec, rd, d, hold, hpoly, Gn, G0)
                        new["hand"] = [round(float(v), 1) for v in q.reshape(-1)]
                    frames[an][f] = new
        cls["source_rig"] = (f"art/rig/godot/rigdata_g2_body_{gender}_<dir>.json (thân v2, xương tay make_spec.ARM_FIX): "
                             "down/up = chien + dời (x, y) theo điểm bàn tay đa giác ARM_FIX; side như chien, trừ khung rig "
                             "trượt điểm cầm (attack 3–5) = xương weapon rig v2 bỏ vệt trượt (art/rig/hand_anchor_g2.py); \"hand\" = đa giác bàn tay cầm (khung tay "
                             "đè lên vũ khí), gear_draw vẽ lại thân + đồ trong đó sau vũ khí")
    return data


if __name__ == "__main__":
    data = json.loads(ANCHOR.read_text(encoding="utf-8"))
    build(data, check="--check" in sys.argv)
    if "--dry" not in sys.argv:
        ANCHOR.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
