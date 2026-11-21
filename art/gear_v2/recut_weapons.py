#!/usr/bin/env python3
"""Cắt lại ảnh vũ khí cầm tay weapon_<loại>_p<n> (32×112 cũ bị cắt tua / cánh nỏ ở mép ô) lên ô rộng hơn.

Nguồn: out/weapon/<loại>_p<n>.png (ảnh vũ khí chéo đã tách nền, từ raw/wp/w*.png). Script cắt gốc không còn,
nên mỗi món được KHỚP lại: tìm phép xoay + co + dời (nguồn → ô 32×112) sao cho kênh alpha khớp ảnh cũ nhất
(bỏ cột mép bị cắt), lưu vào weapon_fit.json. Khi xuất: phần trong ô cũ giữ NGUYÊN pixel ảnh cũ, chỉ phần tràn
ra ngoài (và cột mép bị cắt) lấy từ ảnh dựng lại → nhìn y như cũ, hết bị cắt. Ô mới NEW_W × 112, ảnh cũ đặt
giữa (lệch PAD) → điểm cầm grip.x += PAD trong sprites.json (grip.y giữ nguyên) nên vị trí trên tay không đổi.

  python3 recut_weapons.py fit     # khớp lại (chậm ~1 phút), ghi weapon_fit.json
  python3 recut_weapons.py render  # xuất client/assets/sprites/weapon_*_p1..p6.png + sửa sprites.json
Chạy từ art/gear_v2. Cần: Pillow, numpy, scipy.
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


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "render"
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
