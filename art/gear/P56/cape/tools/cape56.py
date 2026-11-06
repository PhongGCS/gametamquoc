"""
gear/P56/cape/tools/cape56.py — áo choàng P5 Long Văn + P6 Thiên Tướng (dùng chung mọi hệ / giới), 3 hướng + icon.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/P56/cape/tools/cape56.py

Nguồn: raw/cape_up_p56_v1.png (pro, 3 áo nhìn từ sau: P4 (bản chép làm thước) | P5 | P6).
Cách dựng giống gear/cape/tools/cape.py (P1–P4): up = ảnh gốc; down = lật ngang, tối ×0,72 (mặt lót), rộng ×1,6;
side = ép thành dải + vạt loe ra sau. Ô 1x 64×64, neo giữ như P1–P4: down/up (32,7), side (46,7) — client lấy neo theo
hướng từ cape_anchor.json image.anchor, nên KHÔNG đổi neo / ô.
P5: cỡ như P4 (tới bắp chân). P6: dài hơn (tới mắt cá) — chiều cao theo bảng H.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

A = Path(__file__).resolve().parents[4]                 # art/
sys.path.insert(0, str(A / "tools"))
from process_sprite import add_outer_outline, finish_cell, remove_background, resize_premult  # noqa: E402

C = A / "gear/P56/cape"
CELL = 64
UP_W, DOWN_K = 34, 1.6
SIDE_W, SIDE_FLARE = 14, 23
H = {  # (up, down, side) chiều cao áo 1x. P1–P4: 38/44/41 (cổ hero y≈67 → gấu ≈ bắp chân)
    5: (38, 44, 41),
    6: (47, 53, 50),          # +9 px: gấu ≈ mắt cá (chân y=119)
}
P6_FLARE = 27                 # vạt side P6 loe xa hơn một chút
ANCHORS = {"up": (32, 7), "down": (32, 7), "side": (46, 7)}
COLLAR_FRAC = 0.06


def cutn(path, n):
    rgb, fg, _ = remove_background(Image.open(path).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    solid = rgba[..., 3] > 127
    lab, k = ndimage.label(solid)
    sz = ndimage.sum(solid, lab, range(1, k + 1))
    big = sorted([i + 1 for i in np.nonzero(sz > 5000)[0]], key=lambda i: np.nonzero(lab == i)[1].mean())
    assert len(big) == n, f"tìm thấy {len(big)} áo"
    outs = []
    for i in big:
        m = ndimage.binary_dilation(ndimage.binary_fill_holes(lab == i), iterations=3)
        ys, xs = np.nonzero(m)
        piece = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        piece[~m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 3] = 0
        outs.append(piece)
    return outs


def tone_p5(piece):
    """vải đen: đẩy mặt vải sáng về lam xám #4A5A78 (brief P5: đen chỉ ở khe/bóng, không thành khối tối ở 1x)."""
    p = piece.copy()
    rgb = p[..., :3].astype(float)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    cloth = (mx > 30) & (mx < 110) & (sat < 0.45) & (p[..., 3] > 0)   # không đụng vàng / ngọc / nét viền
    lum = rgb.mean(-1)
    t = np.clip((lum - 34) / 34, 0, 1)[..., None] ** 1.2                     # 0 = khe tối, 1 = mặt sáng
    lo, hi = np.array([0x2B, 0x2A, 0x30], float), np.array([0x4A, 0x5A, 0x78], float)
    new = lo * (1 - t) + hi * t
    rgb[cloth] = new[cloth]
    p[..., :3] = rgb.clip(0, 255).astype(np.uint8)
    return p


def lining_p5(piece):
    """mặt lót hướng down: bỏ rồng thêu (vàng ở giữa thân áo) — chỉ giữ viền vàng gấu / cổ + khoá ngọc."""
    p = piece.copy()
    h, w = p.shape[:2]
    rgb = p[..., :3].astype(int)
    gold = (rgb[..., 0] > 120) & (rgb[..., 0] - rgb[..., 2] > 50) & (p[..., 3] > 0)
    yy, xx = np.mgrid[:h, :w]
    mid = (yy > 0.25 * h) & (yy < 0.86 * h) & (xx > 0.2 * w) & (xx < 0.8 * w)
    kill = ndimage.binary_dilation(gold & mid, iterations=4) & mid
    cloth = (~kill) & mid & (p[..., 3] > 0) & (rgb.max(-1) > 35) & (rgb.max(-1) < 110)
    fill = np.median(p[cloth][:, :3], axis=0).astype(np.uint8)
    p[kill & (p[..., 3] > 0), :3] = fill
    return p


def shear_side(piece, flare_px):
    h, w = piece.shape[:2]
    tw = max(8, round(w * SIDE_W / UP_W))
    flare = round(w * flare_px / UP_W)
    narrow = resize_premult(piece, (tw, h))
    out = np.zeros((h, tw + flare + 4, 4), np.uint8)
    for y in range(h):
        t = (y / (h - 1)) ** 1.6
        dx = round(flare * (1 - t))
        out[y, dx:dx + tw] = narrow[y]
    return out


def to_cell(img, target_w, target_h, mirror=False, dark=1.0, anchor_x=None, ANCHOR=(32, 7)):
    if mirror:
        img = img[:, ::-1].copy()
    if dark != 1.0:
        img = img.copy()
        lum = img[..., :3].astype(float).mean(-1)
        m = lum > 70
        img[m, :3] = (img[m, :3] * dark).astype(np.uint8)
    h, w = img.shape[:2]
    s = 2 * target_w / w
    w2, h2 = round(w * s), round(2 * target_h)
    small = resize_premult(img, (w2, h2))
    cell = np.zeros((CELL * 2, CELL * 2, 4), np.uint8)
    ax = (anchor_x if anchor_x is not None else w / 2) * s
    ay = COLLAR_FRAC * h2
    ox, oy = round(ANCHOR[0] * 2 - ax), round(ANCHOR[1] * 2 - ay)
    y0, x0 = max(0, oy), max(0, ox)
    y1, x1 = min(CELL * 2, oy + h2), min(CELL * 2, ox + w2)
    assert (y0, x0, y1, x1) == (oy, ox, oy + h2, ox + w2), "áo tràn ô"
    cell[y0:y1, x0:x1] = small[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    cell = add_outer_outline(cell, 2)
    return finish_cell(cell, (CELL, CELL))


def icon(src):
    h, w = src.shape[:2]
    s = 104 / max(h, w)
    small = resize_premult(src, (round(w * s), round(h * s)))
    cell = np.zeros((128, 128, 4), np.uint8)
    oy, ox = (128 - small.shape[0]) // 2, (128 - small.shape[1]) // 2
    cell[oy:oy + small.shape[0], ox:ox + small.shape[1]] = small
    return finish_cell(add_outer_outline(cell, 2), (64, 64))


def edge(c):
    return bool(c[0, :, 3].any() or c[-1, :, 3].any() or c[:, 0, 3].any() or c[:, -1, 3].any())


def main():
    p4, p5, p6 = cutn(C / "raw/cape_up_p56_v1.png", 3)
    p5 = tone_p5(p5)
    (C / "work").mkdir(exist_ok=True)
    out = C / "sprites"
    out.mkdir(exist_ok=True)
    entries = {}
    for n, piece in ((5, p5), (6, p6)):
        Image.fromarray(piece).save(C / f"work/cape_p{n}_src.png")
        uh, dh, sh = H[n]
        side = shear_side(piece, P6_FLARE if n == 6 else SIDE_FLARE)
        res = {
            "up": to_cell(piece, UP_W, uh, ANCHOR=ANCHORS["up"]),
            "down": to_cell(lining_p5(piece) if n == 5 else piece, round(UP_W * DOWN_K), dh, mirror=True,
                            dark=0.9 if n == 5 else 0.82, ANCHOR=ANCHORS["down"]),   # lót: P5 đen bỏ rồng; P6 son tối nhẹ
            "side": to_cell(side, round(UP_W * side.shape[1] / piece.shape[1]), sh,
                            anchor_x=side.shape[1] - piece.shape[1] * SIDE_W / UP_W * 0.15,   # neo gần mép phải (vai)
                            ANCHOR=ANCHORS["side"]),
        }
        for d, (c2, c1) in res.items():
            Image.fromarray(c2).save(out / f"cape_p{n}_{d}@2x.png")
            Image.fromarray(c1).save(out / f"cape_p{n}_{d}.png")
            ys, xs = np.nonzero(c1[..., 3] > 0)
            layer = "over_sheet_under_head" if d == "up" else "behind_sheet"
            meta = {"cell": [CELL, CELL], "anchor": list(ANCHORS[d]), "tier": n, "dir": d, "layer": layer,
                    "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}
            (out / f"cape_p{n}_{d}.json").write_text(json.dumps(meta, ensure_ascii=False))
            entries[f"cape_p{n}_{d}"] = {"cell": [CELL, CELL], "anchor": list(ANCHORS[d]), "layer": "cape", "draw": layer,
                                         "tier": n, "dir": d, "anchor_file": "cape_anchor.json"}
            print(f"cape_p{n}_{d}: bbox {meta['bbox']}, chạm mép {edge(c1)} / @2x {edge(c2)}")
        c2, c1 = icon(piece)
        Image.fromarray(c2).save(out / f"icon_cape_p{n}@2x.png")
        Image.fromarray(c1).save(out / f"icon_cape_p{n}.png")
        print(f"icon_cape_p{n}: chạm mép {edge(c1)}")
    (C / "sprites_entries.json").write_text(json.dumps(entries, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
