"""
gear/cape/tools/cape.py — áo choàng P1–P4 (dùng chung mọi hệ / giới), 3 hướng.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/cape/tools/cape.py

Nguồn: gear/cape/raw/cape_up_v1.png (pro, 4 áo choàng nhìn từ sau, P1→P4).
  up   = ảnh gốc (nhìn từ sau), rộng UP_W px ở 1x — vẽ TRÊN sheet giáp, DƯỚI mũ / tóc.
  down = ảnh up lật ngang, tối ×0,72 (mặt lót trong), to hơn (DOWN_K) — vẽ SAU sheet (chỉ lộ vạt hai bên + dưới gấu).
  side = ảnh up ép ngang thành dải hẹp + vạt dưới loe ra sau (sang trái, nhân vật quay phải) — vẽ SAU sheet.
Ô 1x 64×64 (@2x 128). Điểm neo = tâm cổ áo (đặt trùng điểm cổ `neck` trong cape_anchor.json), ghi trong cape_p<n>_<dir>.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

A = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(A / "tools"))
from process_sprite import add_outer_outline, finish_cell, remove_background, resize_premult  # noqa: E402

C = A / "gear/cape"
CELL = 64
UP_W, DOWN_K = 34, 1.6          # bề ngang áo hướng up (1x); hướng down to hơn để lộ vạt sau người
UP_H, DOWN_H, SIDE_H = 38, 44, 41  # chiều cao áo (1x): tới bắp chân (cổ y≈67, chân y=118)
SIDE_W, SIDE_FLARE = 14, 23       # bề ngang dải áo hướng side (1x, ở cổ) + độ loe ra sau ở gấu (1x)
ANCHORS = {"up": (32, 7), "down": (32, 7), "side": (46, 7)}   # điểm neo trong ô 1x (side: áo loe sang trái)
COLLAR_FRAC = 0.06               # tâm cổ áo cách đỉnh áo (theo chiều cao áo)


def cut4(path):
    rgb, fg, _ = remove_background(Image.open(path).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    solid = rgba[..., 3] > 127
    lab, n = ndimage.label(solid)
    sz = ndimage.sum(solid, lab, range(1, n + 1))
    big = sorted([i + 1 for i in np.nonzero(sz > 5000)[0]], key=lambda i: np.nonzero(lab == i)[1].mean())
    assert len(big) == 4, f"tìm thấy {len(big)} áo"
    outs = []
    for i in big:
        m = ndimage.binary_dilation(lab == i, iterations=3)
        ys, xs = np.nonzero(m)
        piece = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        piece[~m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 3] = 0
        outs.append(piece)
    return outs


def shear_side(piece):
    """ép ngang + loe vạt ra sau (trái). Trả ảnh lớn (độ phân giải gốc)."""
    h, w = piece.shape[:2]
    tw = max(8, round(w * SIDE_W / UP_W))                 # bề ngang dải ở tỉ lệ gốc
    flare = round(w * SIDE_FLARE / UP_W)
    narrow = resize_premult(piece, (tw, h))
    W = tw + flare + 4
    out = np.zeros((h, W, 4), np.uint8)
    for y in range(h):
        t = (y / (h - 1)) ** 1.6
        dx = round(flare * (1 - t))                       # đỉnh lệch phải (vai), gấu sang trái
        row = narrow[y]
        # bề rộng hàng tăng nhẹ về phía gấu
        out[y, dx:dx + tw] = row
    return out


def to_cell(img, target_w, target_h, mirror=False, dark=1.0, anchor_top_frac=COLLAR_FRAC, anchor_x=None, ANCHOR=(32, 7)):
    if mirror:
        img = img[:, ::-1].copy()
    if dark != 1.0:
        img = img.copy()
        lum = img[..., :3].astype(float).mean(-1)
        m = lum > 70                                           # giữ nét viền
        img[m, :3] = (img[m, :3] * dark).astype(np.uint8)
    h, w = img.shape[:2]
    s = 2 * target_w / w                                       # @2x (ngang)
    w2, h2 = round(w * s), round(2 * target_h)
    small = resize_premult(img, (w2, h2))
    cell = np.zeros((CELL * 2, CELL * 2, 4), np.uint8)
    ax = (anchor_x if anchor_x is not None else w / 2) * s
    ay = anchor_top_frac * h2
    ox, oy = round(ANCHOR[0] * 2 - ax), round(ANCHOR[1] * 2 - ay)
    y0, x0 = max(0, oy), max(0, ox)
    y1, x1 = min(CELL * 2, oy + h2), min(CELL * 2, ox + w2)
    cell[y0:y1, x0:x1] = small[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    cell = add_outer_outline(cell, 2)
    return finish_cell(cell, (CELL, CELL))


def main():
    capes = cut4(C / "raw/cape_up_v1.png")
    (C / "sprites").mkdir(exist_ok=True)
    for n, piece in enumerate(capes, 1):
        Image.fromarray(piece).save(C / f"work/cape_p{n}_src.png")
        side = shear_side(piece)
        res = {
            "up": to_cell(piece, UP_W, UP_H, ANCHOR=ANCHORS["up"]),
            "down": to_cell(piece, round(UP_W * DOWN_K), DOWN_H, mirror=True, dark=0.72, ANCHOR=ANCHORS["down"]),
            # side: neo ở mép phải-trên của dải (vai), không phải giữa ảnh
            "side": to_cell(side, round(UP_W * side.shape[1] / piece.shape[1]), SIDE_H,
                            anchor_x=side.shape[1] - piece.shape[1] * SIDE_W / UP_W * 0.15, ANCHOR=ANCHORS["side"]),   # neo gần mép phải: dải áo nằm sau gáy, loe ra sau lưng
        }
        for d, (c2, c1) in res.items():
            Image.fromarray(c2).save(C / f"sprites/cape_p{n}_{d}@2x.png")
            Image.fromarray(c1).save(C / f"sprites/cape_p{n}_{d}.png")
            ys, xs = np.nonzero(c1[..., 3] > 0)
            meta = {"cell": [CELL, CELL], "anchor": list(ANCHORS[d]), "tier": n, "dir": d,
                    "layer": "over_sheet_under_head" if d == "up" else "behind_sheet",
                    "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}
            (C / f"sprites/cape_p{n}_{d}.json").write_text(json.dumps(meta, ensure_ascii=False))
            print(f"cape_p{n}_{d}: bbox {meta['bbox']}, chạm mép: "
                  f"{bool(c1[0].any() or c1[-1].any() or c1[:, 0].any() or c1[:, -1].any())}")


if __name__ == "__main__":
    main()
