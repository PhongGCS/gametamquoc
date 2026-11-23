#!/usr/bin/env python3
"""Cắt lại ảnh vũ khí cầm tay weapon_<loại>_p<n> (32×112 cũ bị cắt tua / cánh nỏ ở mép ô) lên ô rộng hơn.

Nguồn: out/weapon/<loại>_p<n>.png (ảnh vũ khí chéo đã tách nền, từ raw/wp/w*.png). Script cắt gốc không còn,
nên mỗi món được KHỚP lại: tìm phép xoay + co + dời (nguồn → ô 32×112) sao cho kênh alpha khớp ảnh cũ nhất
(bỏ cột mép bị cắt), lưu vào weapon_fit.json. Khi xuất: phần trong ô cũ giữ NGUYÊN pixel ảnh cũ, chỉ phần tràn
ra ngoài (và cột mép bị cắt) lấy từ ảnh dựng lại → nhìn y như cũ, hết bị cắt. Ô mới NEW_W × 112, ảnh cũ đặt
giữa (lệch PAD) → điểm cầm grip.x += PAD trong sprites.json (grip.y giữ nguyên) nên vị trí trên tay không đổi.

  python3 recut_weapons.py fit     # khớp lại (chậm ~1 phút), ghi weapon_fit.json
  python3 recut_weapons.py render  # xuất client/assets/sprites/weapon_*_p1..p6.png + sửa sprites.json (+ bước strings)
  python3 recut_weapons.py strings # chỉ bước dây cung / dây nỏ (dưới đây)
Chạy từ art/gear_v2. Cần: Pillow, numpy, scipy.

Bước strings (cung / nỏ P0–P6): dây là nét mảnh (≤ 2 px) nối hai đầu cánh, tách khỏi thân cung / báng nỏ trừ chỗ
chạm đầu cánh. Tách nét mảnh = alpha trừ phần còn lại sau phép mở 3×3, giữ mảng dài thẳng hàng (PCA), nối dài tới chỗ
chạm phần dày → toạ độ đầu cánh. Ghi:
  - client/assets/sprites/weapon_<cung|no>_p<n>_ns.png: cùng ảnh, bỏ dây (gear_draw.gd vẽ dây bằng 2 đoạn thẳng: cung
    kéo dây về tay khi ngắm, nỏ bật thẳng khi bắn);
  - hand_anchor.json "strings"."weapon_<…>": a / b = đầu cánh (toạ độ ảnh, tâm điểm ảnh ở +0,5; cung: a trên, nỏ:
    a trái), side (cung) =
    hướng phía dây so với thân cung (px ảnh, đơn vị), col = màu RGBA dây (lấy trên nét cũ), w = độ dày (px ảnh),
    front = "down" nếu đầu bắn của ảnh nỏ ở DƯỚI (bản P1–P6 vẽ mũi tên đồng chĩa xuống, dây giương hội tụ về đỉnh
    báng) → khi ngắm xoay thêm 180° cho mũi nỏ chĩa tới trước, dây giương quay về phía người bắn.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage, optimize

HERE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(HERE, "../../client/assets/sprites")
BAK = os.path.join(HERE, "out/weapon_32")  # bản 32×112 gốc (giữ để chạy lại render)
FIT = os.path.join(HERE, "weapon_fit.json")
TYPES = ["dao", "thuong", "truong", "quat", "cung", "no"]
OW, H = 32, 112
NEW_W = 80
PAD = (NEW_W - OW) // 2
SS = 3  # siêu lấy mẫu khi dựng
FRESH = {"thuong_p6"}  # out/weapon/<nm>.png đã sửa (spear_p6_head.py: thu nhỏ mũi) → không giữ pixel bản 32 cũ


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"), dtype=np.float32) / 255.0


def render(src, prm, w, h, ox):
    """prm = (θ, s, cx, cy, px, py): điểm ô (x, y) ← nguồn c + s·R(θ)·((x, y) − p). ox: dời ô (pad)."""
    th, s, cx, cy, px, py = prm
    ys, xs = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32)
    xs = (xs + 0.5) / SS - 0.5 - ox - px
    ys = (ys + 0.5) / SS - 0.5 - py
    c, si = np.cos(th), np.sin(th)
    sx = cx + s * (c * xs - si * ys)
    sy = cy + s * (si * xs + c * ys)
    pre = src.copy()
    pre[..., :3] *= pre[..., 3:4]
    out = np.stack([ndimage.map_coordinates(pre[..., k], [sy, sx], order=1, cval=0.0) for k in range(4)], -1)
    out = out.reshape(h, SS, w, SS, 4).mean((1, 3))
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 1e-4, out[..., :3] / np.maximum(a, 1e-4), 0)
    return out


def pca(a):
    ys, xs = np.nonzero(a > 0.5)
    m = np.array([xs.mean(), ys.mean()])
    cov = np.cov(np.stack([xs - m[0], ys - m[1]]))
    ev, vec = np.linalg.eigh(cov)
    v = vec[:, 1]
    return m, np.arctan2(v[1], v[0]), np.sqrt(ev[1])


def fit_one(name):
    src = load(os.path.join(HERE, "out/weapon", name + ".png"))
    old = load(os.path.join(BAK, "weapon_" + name + ".png"))
    ta = old[..., 3]
    wmask = np.ones_like(ta)
    wmask[:, :2] = wmask[:, -2:] = 0  # bỏ cột mép (bị cắt)
    (ms, ans, ls), (mt, ant, lt) = pca(src[..., 3]), pca(ta)
    s0 = ls / lt
    best = None
    for flip in (0.0, np.pi):
        th0 = ans - ant + flip
        x0 = [th0, s0, ms[0], ms[1], mt[0], mt[1]]

        def loss(v):
            p = [v[0], v[1], v[2], v[3], mt[0], mt[1]]
            r = render(src, p, OW, H, 0)
            return float((((r[..., 3] - ta) ** 2) * wmask).mean())
        res = optimize.minimize(loss, x0[:4], method="Nelder-Mead",
                                options={"xatol": 1e-3, "fatol": 1e-6, "maxiter": 600,
                                         "initial_simplex": None})
        if best is None or res.fun < best[0]:
            best = (res.fun, [float(res.x[0]), float(res.x[1]), float(res.x[2]), float(res.x[3]), float(mt[0]), float(mt[1])])
    return best


# ---------------------------------------------------------------- dây cung / dây nỏ (bước strings, xem docstring)
ANCHOR = os.path.join(SPR, "hand_anchor.json")
STRING_TYPES = ("cung", "no")
FRONT_DOWN = {"no_p%d" % n for n in range(1, 7)}  # ảnh nỏ P1–P6: mũi tên đồng / bánh xe ở đầu DƯỚI ảnh (đầu bắn)
S_ALPHA = 0.04   # ngưỡng có hình
S_NEAR = 1.3     # px: điểm mảnh cách đường dây ≤ chừng này = thuộc dây
# nỏ: nét dây PHẢI (px ảnh) khi quá ngắn / lẫn tua (P3, P5 tua xanh, P6 cánh lông + lấp lánh, P0 cánh mảnh)
# (mép báng, đầu cánh). P0 (ảnh 32 cũ): cánh nỏ mảnh ≤ 2 px như dây → tự dò lẫn sang cánh
TIP_R = {"no_p0": ((16.0, 49.0), (21.0, 45.0)), "no_p3": ((45.0, 42.0), (52.0, 49.0)), "no_p5": ((45.0, 43.5), (50.0, 47.5)),
         "no_p6": ((45.0, 42.0), (52.0, 48.5))}
TIP_R_ALL = {"no_p0"}


def _thin_parts(a):
    """(mask, thick, thin, nhãn, các mảng mảnh dạng đoạn thẳng [{px, w, m, d, t0, t1}])."""
    mask = a > S_ALPHA
    thick = ndimage.binary_opening(mask, structure=np.ones((3, 3), bool))
    thin = mask & ~thick
    lab, n = ndimage.label(thin, structure=np.ones((3, 3)))
    segs = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 4:
            continue
        P = np.stack([xs, ys], 1).astype(float)
        w = a[ys, xs]
        m = (P * w[:, None]).sum(0) / w.sum()
        ev, vec = np.linalg.eigh(np.cov((P - m).T, aweights=w))
        d = vec[:, 1]
        t = (P - m) @ d
        if t.max() - t.min() < 4 or ev[0] > 1.2:
            continue
        segs.append({"id": i, "m": m, "d": d, "t0": t.min(), "t1": t.max(), "w": float(w.sum())})
    return mask, thick, thin, lab, segs


def _line_pixels(thin, a, m, d):
    """điểm mảnh nằm sát đường thẳng (m, d) → (ys, xs, t)."""
    ys, xs = np.nonzero(thin)
    P = np.stack([xs, ys], 1).astype(float) - m
    t = P @ d
    off = np.abs(P @ np.array([-d[1], d[0]]))
    k = off <= S_NEAR
    return ys[k], xs[k], t[k]


def _reach_thick(thick, m, d, t, sgn, limit=8.0):
    """đi tiếp dọc đường dây từ t theo chiều sgn tới khi chạm phần dày (đầu cánh / báng) → điểm chạm."""
    h, w = thick.shape
    s = 0.0
    while s <= limit:
        p = m + d * (t + sgn * s)
        x, y = int(round(p[0])), int(round(p[1]))
        if 0 <= x < w and 0 <= y < h and thick[y, x]:
            return p
        s += 0.5
    return m + d * (t + sgn * 1.0)


def _string_style(img, ys, xs, length):
    a = img[ys, xs, 3]
    wt = a * a
    rgb = (img[ys, xs, :3] * wt[:, None]).sum(0) / max(wt.sum(), 1e-6)
    ink = float(a.sum()) / max(length, 1.0)  # alpha cộng dồn / chiều dài ≈ độ dày thật của nét (px)
    col = [round(float(v), 3) for v in rgb] + [round(float(min(1.0, max(0.35, ink))), 3)]
    return col, round(float(max(1.0, min(2.0, ink))), 2)


def string_of(nm, img):
    """→ (ảnh bỏ dây, dữ liệu dây) hoặc (None, None) nếu không tìm thấy dây."""
    a = img[..., 3]
    mask, thick, thin, lab, segs = _thin_parts(a)
    out = img.copy()
    grip_x = float(np.average(np.nonzero(thick)[1]))  # trục thân cung / báng nỏ (cột giữa phần dày)
    if nm.startswith("cung"):
        # cung: dây = nét mảnh dài nhất, dọc, nằm bên phải thân cung
        cand = [s for s in segs if abs(s["d"][1]) > 0.8 and s["t1"] - s["t0"] >= 12 and s["m"][0] > grip_x]
        if not cand:
            return None, None
        s = max(cand, key=lambda s: s["t1"] - s["t0"])
        m, d = s["m"], s["d"] * (1 if s["d"][1] > 0 else -1)
        ys, xs, t = _line_pixels(thin, a, m, d)
        k_in = (t >= s["t0"] - 12) & (t <= s["t1"] + 12)  # mảnh thẳng hàng (dây bị tua / lông vũ cắt đoạn)
        ys, xs, t = ys[k_in], xs[k_in], t[k_in]
        A = _reach_thick(thick, m, d, t.min(), -1)
        Bp = _reach_thick(thick, m, d, t.max(), +1)
        out[ys, xs] = 0
        col, w = _string_style(img, ys, xs, t.max() - t.min() + 1)
        # phía dây so với thân cung: từ tâm phần dày (thân cung) sang đường dây, vuông góc dây
        nrm = np.array([d[1], -d[0]])
        body = np.stack(np.nonzero(thick)[::-1], 1).astype(float).mean(0)
        if (m - body) @ nrm < 0:
            nrm = -nrm
        data = {"a": [round(float(v) + 0.5, 2) for v in A], "b": [round(float(v) + 0.5, 2) for v in Bp],
                "side": [round(float(v), 3) for v in nrm], "col": col, "w": w}
        return out, data
    # nỏ: dây giương hình chữ V, đầu cánh → chốt lẫy trên báng. Nét trái dài (đầu cánh trái xa báng) → tự dò; nét phải
    # rất ngắn (đầu cánh phải sát đỉnh báng, P3 / P6 lẫn tua / cánh lông) → tự dò nếu ra 1 đoạn đi về đúng chốt lẫy,
    # không thì lấy đầu cánh phải trong TIP_R (đo trên ảnh phóng to). Điểm dây bên phải bỏ theo đoạn chốt → đầu cánh +
    # màu gần màu dây (không đụng tua / cánh lông).
    left = [s for s in segs if s["m"][0] < grip_x and s["t1"] - s["t0"] >= 4]
    if not left:
        return None, None
    s = max(left, key=lambda s: s["w"])
    m, d = s["m"], s["d"]
    ys, xs, t = _line_pixels(thin, a, m, d)
    k_in = (t >= s["t0"] - 2) & (t <= s["t1"] + 2)
    ys, xs, t = ys[k_in], xs[k_in], t[k_in]
    e0 = _reach_thick(thick, m, d, t.min(), -1)
    e1 = _reach_thick(thick, m, d, t.max(), +1)
    tip_l = e0 if abs(e0[0] - grip_x) > abs(e1[0] - grip_x) else e1
    col, w = _string_style(img, ys, xs, t.max() - t.min() + 1)
    out[ys, xs] = 0
    if nm in TIP_R:
        end_r, tip_r = (np.array(v, float) for v in TIP_R[nm])
    else:
        right = [s for s in segs if s["m"][0] > grip_x and s["t1"] - s["t0"] >= 3]
        if not right:
            return None, None
        s = max(right, key=lambda s: s["w"])
        e0 = _reach_thick(thick, s["m"], s["d"], s["t0"], -1)
        e1 = _reach_thick(thick, s["m"], s["d"], s["t1"], +1)
        tip_r, end_r = (e0, e1) if abs(e0[0] - grip_x) > abs(e1[0] - grip_x) else (e1, e0)
    # bỏ nét phải: điểm sát đoạn mép báng → đầu cánh phải (trừ 1 px hai đầu), màu gần màu dây
    L = np.hypot(*(tip_r - end_r))
    dd = (tip_r - end_r) / max(L, 1e-6)
    yy, xx = np.nonzero(a > S_ALPHA)
    P = np.stack([xx, yy], 1).astype(float) - end_r
    tt = P @ dd
    off = np.abs(P @ np.array([-dd[1], dd[0]]))
    cd = np.abs(img[yy, xx, :3] - np.array(col[:3])).max(1)
    ext = 1.0 if nm in TIP_R else 2.5  # tự dò: đoạn sát báng dính viền báng (thuộc phần dày) → bỏ lấn thêm về phía báng
    faint = img[yy, xx, 3] < 0.35      # điểm mờ khử răng cưa hai bên nét: màu lệch vì pha nền → bỏ theo khoảng cách
    k = (tt > -ext) & (tt < L - 1.0) & (((off <= 1.0) & (cd < 0.2)) | ((off <= 1.4) & faint))
    if nm in TIP_R_ALL:  # nét phải không lẫn tua: bỏ cả viền tối của nét (không lọc màu)
        k = (tt > 0.5) & (tt < L - 0.5) & (off <= 1.3)
    out[yy[k], xx[k]] = 0
    data = {"a": [round(float(v) + 0.5, 2) for v in tip_l], "b": [round(float(v) + 0.5, 2) for v in tip_r],
            "col": col, "w": w}
    if nm in FRONT_DOWN:
        data["front"] = "down"
    return out, data


def strings():
    with open(ANCHOR, encoding="utf-8") as fh:
        anc = json.load(fh)
    table = {}
    for t in STRING_TYPES:
        for n in range(0, 7):
            nm = "%s_p%d" % (t, n)
            src = os.path.join(SPR, "weapon_%s.png" % nm)
            if not os.path.exists(src):
                continue
            img = load(src)
            out, data = string_of(nm, img)
            ns = os.path.join(SPR, "weapon_%s_ns.png" % nm)
            if data is None:
                print("strings: %s — không tìm thấy dây" % nm)
                if os.path.exists(ns):
                    os.remove(ns)
                continue
            o8 = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
            Image.fromarray(o8, "RGBA").save(ns)
            data["ns"] = "weapon_%s_ns" % nm
            table["weapon_" + nm] = data
            print("strings:", nm, data)
    anc["strings"] = table
    with open(ANCHOR, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(anc, ensure_ascii=False, separators=(",", ":")))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "render"
    if mode == "strings":
        strings()
        return
    names = [f"{t}_p{n}" for t in TYPES for n in range(1, 7)]
    os.makedirs(BAK, exist_ok=True)
    for nm in names:  # sao lưu bản 32 gốc 1 lần
        b = os.path.join(BAK, "weapon_" + nm + ".png")
        if not os.path.exists(b):
            im = Image.open(os.path.join(SPR, "weapon_" + nm + ".png"))
            assert im.size == (OW, H), (nm, im.size)
            im.save(b)
    if mode == "fit":
        fits = {}
        for nm in names:
            err, p = fit_one(nm)
            fits[nm] = {"err": round(err, 6), "prm": p}
            print(nm, round(err, 5), flush=True)
        json.dump(fits, open(FIT, "w"), indent=1)
        return
    fits = json.load(open(FIT))
    for nm in names:
        src = load(os.path.join(HERE, "out/weapon", nm + ".png"))
        old = load(os.path.join(BAK, "weapon_" + nm + ".png"))
        new = render(src, fits[nm]["prm"], NEW_W, H, PAD)
        if nm in FRESH:  # nguồn đã sửa hình sau bản 32 gốc → dựng thẳng, không dán pixel cũ
            out = (np.clip(new, 0, 1) * 255 + 0.5).astype(np.uint8)
            out[out[..., 3] < 8] = 0
            Image.fromarray(out, "RGBA").save(os.path.join(SPR, "weapon_" + nm + ".png"))
            continue
        # trong ô cũ giữ pixel cũ, trừ cột mép đang có hình (chỗ bị cắt → nối bằng ảnh dựng lại)
        keep = np.ones((H, OW), bool)
        for c in (0, 1, OW - 2, OW - 1):
            edge = old[:, 0 if c < 2 else OW - 1, 3] > 0.1
            keep[edge, c] = False
        reg = new[:, PAD:PAD + OW]
        reg[keep] = old[keep]
        # chỉ cho tràn ra phía mép nào ảnh cũ thật sự chạm (món không bị cắt → giữ y nguyên, chỉ thêm lề trống)
        if not (old[:, 0, 3] > 0.1).any():
            new[:, :PAD] = 0
        if not (old[:, -1, 3] > 0.1).any():
            new[:, PAD + OW:] = 0
        out = (np.clip(new, 0, 1) * 255 + 0.5).astype(np.uint8)
        out[out[..., 3] < 8] = 0
        Image.fromarray(out, "RGBA").save(os.path.join(SPR, "weapon_" + nm + ".png"))
    strings()
    # sprites.json: mỗi mục 1 dòng → sửa đúng dòng của vũ khí (giữ định dạng file)
    lines = open(os.path.join(SPR, "sprites.json"), encoding="utf-8").read().split("\n")
    for i, ln in enumerate(lines):
        st = ln.strip()
        for nm in names:
            key = '"weapon_%s": ' % nm
            if st.startswith(key):
                m = json.loads(st[len(key):].rstrip(","))
                if m.get("cell") != [NEW_W, H]:
                    m["cell"] = [NEW_W, H]
                    m["grip"][0] = round(m["grip"][0] + PAD, 2)
                    lines[i] = ln[:ln.index(key)] + key + json.dumps(m, ensure_ascii=False) + ("," if st.endswith(",") else "")
    open(os.path.join(SPR, "sprites.json"), "w", encoding="utf-8").write("\n".join(lines))

if __name__ == "__main__":
    main()
