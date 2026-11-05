"""
gear/tools/weapon.py — cắt vũ khí từ ảnh 4 món (1 hàng) + xuất sprite đứng cho game.

  uv run --python 3.12 --with pillow --with numpy --with scipy python gear/tools/weapon.py \
      <raw.png> <loai> <p,p,p,p> [--export p3]

- Tách nền magenta, tách 4 món theo cột trống, mỗi món -> gear/work/rgba/weapon_<loai>_<p>.png (độ phân giải gốc,
  dùng làm ảnh `image` cho rig).
- --export: xuất gear/sprites/weapon_<loai>_<p>.png (+@2x): DỌC, chuôi xuống dưới, cùng cỡ với vũ khí trên rig
  (cao = height_frac × chiều cao người), viền ngoài 2 px @2x, ép màu §6. Ô 1x: 32 × 112.
  Điểm cầm (grip) ghi vào gear/sprites/weapon_<loai>_<p>.json và hand_anchor.json (`types`).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

A = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(A / "tools"))
sys.path.insert(0, str(A / "rig"))
from process_sprite import add_outer_outline, finish_cell, remove_background, resize_premult  # noqa: E402
from rig_build import HEIGHT4  # noqa: E402

# tỉ lệ trên rig (theo art/rig/specs/hero_*.py) — dùng chung cho mọi phẩm cùng loại
TYPES = {"dao": {"height_frac": 0.95, "grip_frac": 0.74}}
CELL1 = (32, 112)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("loai")
    ap.add_argument("tiers")
    ap.add_argument("--export", default="")
    a = ap.parse_args()
    tiers = a.tiers.split(",")
    rgb, fg, _ = remove_background(Image.open(a.raw).convert("RGB"))
    rgba = np.dstack([rgb, (fg * 255).astype(np.uint8)])
    solid = rgba[..., 3] > 127
    # bỏ đốm nhiễu nhỏ trên nền
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    solid = np.isin(lab, 1 + np.nonzero(sizes > 2000)[0])
    rgba[~ndimage.binary_dilation(solid, iterations=3), 3] = 0
    cols = solid.any(0)
    runs, x = [], 0
    while x < len(cols):
        if cols[x]:
            x0 = x
            while x < len(cols) and cols[x]:
                x += 1
            runs.append((x0, x))
        x += 1
    runs = [r for r in runs if r[1] - r[0] > 20]
    assert len(runs) == len(tiers), f"tìm thấy {len(runs)} món, cần {len(tiers)}: {runs}"
    out_w = A / "gear/work/rgba"
    out_w.mkdir(parents=True, exist_ok=True)
    for (x0, x1), p in zip(runs, tiers):
        piece = rgba[:, max(0, x0 - 6):x1 + 6]
        ys = np.nonzero(piece[..., 3].any(1))[0]
        piece = piece[ys.min():ys.max() + 1]
        Image.fromarray(piece).save(out_w / f"weapon_{a.loai}_{p}.png")
        print(f"weapon_{a.loai}_{p}: {piece.shape[1]}×{piece.shape[0]}")
        if p not in a.export.split(","):
            continue
        t = TYPES[a.loai]
        h2 = t["height_frac"] * HEIGHT4 / 2                 # chiều cao @2x (rig: 4x)
        s = h2 / piece.shape[0]
        w2 = max(1, round(piece.shape[1] * s))
        small = resize_premult(piece, (w2, round(h2)))
        iy = np.nonzero(piece[..., 3] > 127)[0]
        gy = iy.min() + t["grip_frac"] * (iy.max() - iy.min() + 1)
        row = np.nonzero(piece[int(gy), :, 3] > 127)[0]
        gx = row.mean()
        W2, H2 = CELL1[0] * 2, CELL1[1] * 2
        cell = np.zeros((H2, W2, 4), np.uint8)
        ox = round(W2 / 2 - gx * s)                           # điểm cầm nằm giữa ô theo chiều ngang
        oy = (H2 - small.shape[0]) // 2
        cell[oy:oy + small.shape[0], ox:ox + small.shape[1]] = small
        cell = add_outer_outline(cell, 2)
        c2, c1 = finish_cell(cell, CELL1)
        Image.fromarray(c2).save(A / f"gear/sprites/weapon_{a.loai}_{p}@2x.png")
        Image.fromarray(c1).save(A / f"gear/sprites/weapon_{a.loai}_{p}.png")
        grip1 = [round(float(ox + gx * s) / 2, 2), round(float(oy + gy * s) / 2, 2)]
        meta = {"type": a.loai, **t, "cell": list(CELL1), "grip_px": grip1,
                "note": "ảnh dọc, mũi lên trên; gắn điểm grip_px vào điểm bàn tay (hand_anchor.json), "
                        "xoay theo góc rot quanh điểm đó"}
        (A / f"gear/sprites/weapon_{a.loai}_{p}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        yy = np.nonzero(c1[..., 3].any(1))[0]
        print(f"  -> sprite 1x {CELL1}, cao {yy.max() - yy.min() + 1}px, grip {grip1}")


if __name__ == "__main__":
    main()
