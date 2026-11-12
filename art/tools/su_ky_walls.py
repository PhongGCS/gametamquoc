"""
art/tools/su_ky_walls.py — tường thành 4 map Sử Ký (uyen, truong_sa, dich_kinh, truong_an): làm từ ảnh tường ngang AI.

  uv run --python 3.12 --with pillow --with numpy python art/tools/su_ky_walls.py client/assets/sprites

Ảnh ngang AI (prop_wall_<s>.png) là MỘT ĐOẠN có đầu mút (cột cờ, ụ đá, viền đen hai đầu) → lặp trong game bị lộ mối.
Script này (đọc bản gốc lưu ở art/su_ky/walls_src/ lần đầu chạy):
  1. prop_wall_<s>.png   — cắt đoạn giữa, độ dài = bội số nhịp răng cưa / cọc (tự đo bằng tự tương quan), nối hai đầu
                           bằng hòa trộn 24 px → ô lặp liền mép (chân ảnh giữ nguyên hàng y 376).
  2. prop_wall_<s>_v.png — tường dọc kiểu prop_wall_xuzhou_v (lan can răng cưa bên trái = dải răng cưa của ảnh ngang
                           xoay 90°, mặt đi giữa = vân mặt tường xoay 90° làm sáng, gờ trong bên phải), cao = 3 nhịp ô ngang.
  3. prop_wall_<s>_corner.png — tháp góc: khối tường ngang rộng 200, cao ×1.35, viền đen hai bên, thêm hàng răng cưa
                           trên đỉnh (uyen: dùng sẵn prop_wall_uyen_corner_ai, đã duyệt).
"""

import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SKINS = {
    # skin: (x0, x1 vùng giữa dùng được, cao dải răng cưa / cọc)
    "uyen": (70, 318, 70),
    "truong_sa": (24, 360, 62),
    "dich_kinh": (24, 360, 66),
    "truong_an": (24, 360, 56),
}
BOTTOM = 377
BLEND = 24
EDGE = np.array([42, 26, 18, 255], float)


def period(img, top, band):
    """Nhịp lặp ngang (px) đo trên dải răng cưa: tự tương quan của profile cột (alpha + độ sáng)."""
    a = img[top : top + band].astype(float)
    prof = (a[..., 3] / 255.0 * 0.6 + a[..., :3].mean(-1) / 255.0 * 0.4).mean(0)
    prof = prof - prof.mean()
    best, bp = -1e9, 48
    for p in range(28, 140):
        c = (prof[:-p] * prof[p:]).mean() / (prof.std() ** 2 + 1e-6)
        if c > best + 0.02:
            best, bp = c, p
    return bp


def seamless(src, x0, x1, p):
    n = max(1, (x1 - x0 - BLEND) // p)
    L = n * p
    s = src[:, x0 : x0 + L + BLEND].astype(float)
    t = s[:, :L].copy()
    for i in range(BLEND):
        k = i / BLEND
        t[:, i] = s[:, L + i] * (1 - k) + s[:, i] * k
    return t, L


def tile_cols(t, w):
    reps = int(np.ceil(w / t.shape[1])) + 1
    return np.concatenate([t] * reps, 1)[:, :w]


def resize(a, w, h):
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)).astype(float)


def outline_v(a, xs):
    for x in xs:
        a[:, x : x + 2] = EDGE
    return a


def main():
    out = Path(sys.argv[1])
    keep = Path(__file__).resolve().parents[1] / "su_ky" / "walls_src"
    keep.mkdir(parents=True, exist_ok=True)
    for s, (x0, x1, band) in SKINS.items():
        name = f"prop_wall_{s}.png"
        if not (keep / name).exists():
            shutil.copy(out / name, keep / name)
        src = np.asarray(Image.open(keep / name).convert("RGBA"))
        ys = np.where(src[..., 3].max(1) > 100)[0]
        top = int(ys.min())
        p = period(src, top, band)
        t, L = seamless(src, x0, x1, p)
        # 1. ngang: ô L px, căn giữa ô 384, chân ở BOTTOM
        h = np.zeros((384, 384, 4), float)
        ox = (384 - L) // 2
        h[:, ox : ox + L] = t
        h[BOTTOM:] = 0
        Image.fromarray(h.astype(np.uint8)).save(out / name)

        # 2. dọc: 128 × (3L) — lan can 8..50, mặt đi 50..110, gờ trong 110..120
        H = 3 * L
        tt = tile_cols(t, H)
        crest = tt[top : top + band]                      # band × H
        face = tt[top + band : BOTTOM]                    # (BOTTOM-top-band) × H
        crest_r = np.rot90(crest, 1)                      # H × band, đỉnh răng cưa quay ra ngoài (trái)
        face_r = np.rot90(face, 1)
        v = np.zeros((H, 128, 4), float)
        par = resize(crest_r, 42, H)
        al = par[..., 3:4] / 255.0
        base = np.array([0, 0, 0, 0], float)
        v[:, 8:50] = par * al + base * (1 - al)
        v[:, 8:50, 3] = par[..., 3]
        walk = resize(face_r, 60, H)
        walk[..., :3] = np.clip(walk[..., :3] * 1.12 + 6, 0, 255)
        walk[:, :6, :3] *= 0.62                           # bóng lan can đổ lên mặt đi
        walk[:, 6:10, :3] *= 0.8
        walk[..., 3] = 255
        v[:, 50:110] = walk
        lip = resize(np.rot90(crest, -1), 10, H)
        lip[..., :3] *= 0.75
        lip[..., 3] = 255
        v[:, 110:120] = lip
        # lan can đặc: chỗ hở giữa răng cưa lộ mặt đi tối
        hole = v[:, 8:50, 3] < 128
        v[:, 8:50][hole] = np.concatenate([walk[:, :42, :3][hole] * 0.55, np.full((hole.sum(), 1), 255.0)], 1)
        v[:, 8:50, 3] = 255
        outline_v(v, [7, 119])
        # khớp tông với ảnh ngang (trung bình màu mặt đi ≈ mặt tường ngang × 1.1)
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).save(out / f"prop_wall_{s}_v.png")

        # 3. góc
        cname = out / f"prop_wall_{s}_corner.png"
        if s == "uyen" and (out / "prop_wall_uyen_corner_ai.png").exists():
            shutil.copy(out / "prop_wall_uyen_corner_ai.png", cname)
            continue
        bw = 200
        body = tile_cols(t, bw)[top:BOTTOM]
        bh = int(body.shape[0] * 1.35)
        body = resize(body, bw, bh)
        crest2 = resize(tile_cols(t, bw)[top : top + band], bw, band)
        c = np.zeros((384, 384, 4), float)
        cx0 = (384 - bw) // 2
        y0 = BOTTOM - bh
        c[y0:BOTTOM, cx0 : cx0 + bw] = body
        # thêm 1 hàng răng cưa cao hơn đỉnh tháp (chòi canh thấp)
        yc = max(0, y0 - band // 2)
        a2 = crest2[: y0 - yc + band // 2, :, 3:4] / 255.0
        reg = c[yc : yc + a2.shape[0], cx0 : cx0 + bw]
        reg[..., :3] = crest2[: a2.shape[0], :, :3] * a2 + reg[..., :3] * (1 - a2)
        reg[..., 3] = np.maximum(reg[..., 3], crest2[: a2.shape[0], :, 3])
        col = c[..., 3] > 100
        for x in (cx0, cx0 + bw - 3):
            c[:, x : x + 3][col[:, x : x + 3]] = EDGE
        c[BOTTOM - 3 : BOTTOM, cx0 : cx0 + bw] = EDGE
        Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(cname)
        print(s, "nhịp", p, "ô", L)


if __name__ == "__main__":
    main()
