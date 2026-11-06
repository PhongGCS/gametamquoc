"""
gear/P56/muu/nam/tools/fixfeet.py — ảnh pro nữ vẽ chân dài hơn ảnh rig gốc (đáy giày thấp hơn 11–56 px ở 896×1200).
Nén dọc đoạn chân [y0, đáy mới] về [y0, đáy gốc], y0 = đáy gốc − SPAN; thân / đầu không đổi -> pivot đúng y=119.
  uv run --python 3.12 --with pillow --with numpy python gear/P56/muu/nam/tools/fixfeet.py <phẩm> <dir>...
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = Path(__file__).resolve().parents[1]
A = Path(__file__).resolve().parents[5]
SPAN = 160


def main():
    tier, dirs = sys.argv[1], sys.argv[2:]
    for d in dirs:
        p = N / f"work/rgba/muu_nam_{tier}_{d}_v1.png"
        im = np.asarray(Image.open(p).convert("RGBA"))
        ref = np.asarray(Image.open(A / f"buoc2/work/rgba/muu_nam_{d}_rig_v1.png").convert("RGBA"))
        b_new = np.nonzero((im[..., 3] > 127).any(1))[0].max()
        b_ref = np.nonzero((ref[..., 3] > 127).any(1))[0].max()
        if b_new - b_ref <= 3:
            print(f"{d}: đáy {b_new} / gốc {b_ref} — giữ nguyên")
            continue
        y0 = b_ref - SPAN
        seg = Image.fromarray(im[y0:b_new + 1])
        pm = np.asarray(seg).astype(np.float32)
        pm[..., :3] *= pm[..., 3:4] / 255
        h = b_ref - y0 + 1
        ch = [np.asarray(Image.fromarray(pm[..., i], "F").resize((im.shape[1], h), Image.BICUBIC)) for i in range(4)]
        o = np.dstack(ch).clip(0, 255)
        a = o[..., 3:4]
        o[..., :3] = np.where(a > 0, o[..., :3] * 255 / np.maximum(a, 1e-6), 0)
        out = im.copy()
        out[y0:] = 0
        out[y0:y0 + h] = o.clip(0, 255).astype(np.uint8)
        Image.fromarray(out).save(p)
        print(f"{d}: đáy {b_new} -> {b_ref} (nén chân {b_new - y0 + 1} -> {h} px)")


if __name__ == "__main__":
    main()
